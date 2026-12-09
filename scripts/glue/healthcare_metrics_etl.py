import sys, json, boto3
from functools import reduce
from datetime import datetime, timezone
from awsglue.utils import getResolvedOptions
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.context import SparkContext
from pyspark.sql import functions as F, Window

args = getResolvedOptions(sys.argv, ['JOB_NAME'])
glue = GlueContext(SparkContext.getOrCreate())
spark = glue.spark_session
spark.conf.set('spark.sql.ansi.enabled', 'false')
spark.conf.set('spark.sql.session.timeZone', 'UTC')
job = Job(glue)
job.init(args['JOB_NAME'], args)
bucket = 'healthcare-metrics-datalake-melkamu'
base = f's3://{bucket}/'
s3 = boto3.client('s3')
manifest = json.loads(s3.get_object(Bucket=bucket, Key='metadata/manifests/google_drive_manifest.json')['Body'].read())
def source(name):
    entries = [v for v in manifest['files'].values() if v['name'] == name]
    if len(entries) != 1 or not entries[0]['s3_key'].startswith('bronze/'):
        raise ValueError(f'Invalid manifest entry: {name}')
    return base + entries[0]['s3_key']
def read(name, encoding):
    return spark.read.options(header=True, encoding=encoding, mode='FAILFAST', escape='"').csv(source(name))
cat = ['Hrs_RNDON','Hrs_RNadmin','Hrs_RN','Hrs_LPNadmin','Hrs_LPN','Hrs_CNA','Hrs_NAtrn','Hrs_MedAide']
emp = [c+'_emp' for c in cat]; ctr = [c+'_ctr' for c in cat]; hours = cat+emp+ctr
staff = read('PBJ_Daily_Nurse_Staffing_Q2_2024.csv','ISO-8859-1').select('PROVNUM','PROVNAME','CITY','STATE','WorkDate','MDScensus',*hours)
staff = staff.withColumn('provider_id', F.upper(F.trim('PROVNUM'))).withColumn('work_date',F.to_date('WorkDate','yyyyMMdd')).withColumn('resident_census',F.col('MDScensus').cast('double'))
for c in hours: staff = staff.withColumn(c,F.col(c).cast('double'))
staff = staff.cache()
checks=[]
def check(name, actual, expected, blocking=True):
    checks.append(dict(rule=name,actual=actual,expected=expected,status='PASS' if actual==expected else ('FAIL' if blocking else 'REVIEW')))
def count_if(expr): return F.sum(F.when(expr,1).otherwise(0))
def any_of(exprs): return reduce(lambda a,b:a|b,exprs)
def total(cols): return reduce(lambda a,b:a+b,[F.col(c) for c in cols])
measurements=hours+['resident_census']
summary=staff.agg(F.count('*').alias('n'),count_if(F.col('provider_id').isNull()|(F.col('provider_id')=='')|F.col('work_date').isNull()).alias('bad_key'),count_if(any_of([F.col(c).isNull()|F.isnan(c) for c in measurements])).alias('missing'),count_if(any_of([F.col(c)<0 for c in measurements])).alias('negative'),*[count_if(F.abs(F.col(c)-F.col(c+'_emp')-F.col(c+'_ctr'))>0.020000001).alias(c) for c in cat]).first().asDict()
check('Source row count baseline',summary['n'],1325324,False)
for k in ['bad_key','missing','negative']: check(k,summary[k],0)
for c in cat: check(c+' reconciliation',summary[c],0,False)
check('Duplicate source keys',staff.groupBy('provider_id','work_date').count().filter('count > 1').count(),0)
mapping={'CMS Certification Number (CCN)':'provider_id','Provider Name':'facility_name','City/Town':'city','State':'state','ZIP Code':'zip_code','Ownership Type':'ownership_type','Provider Type':'provider_type','Number of Certified Beds':'certified_beds','Provider Resides in Hospital':'in_hospital','Overall Rating':'overall_rating','Staffing Rating':'staffing_rating','Processing Date':'provider_processing_date'}
providers=read('NH_ProviderInfo_Oct2024.csv','UTF-8').select(*[F.col('`'+k+'`').alias(v) for k,v in mapping.items()]).withColumn('provider_id',F.upper(F.trim('provider_id')))
for c in ['certified_beds','overall_rating','staffing_rating']: providers=providers.withColumn(c,F.col(c).cast('long'))
check('Missing provider IDs',providers.filter(F.col('provider_id').isNull()|(F.col('provider_id')=='')).count(),0)
check('Duplicate provider IDs',providers.groupBy('provider_id').count().filter('count > 1').count(),0)
providers=providers.withColumn('provider_match_status',F.lit('MATCHED'))
fallback=staff.join(providers.select('provider_id'),'provider_id','left_anti').withColumn('_rn',F.row_number().over(Window.partitionBy('provider_id').orderBy('work_date','PROVNAME','CITY','STATE'))).filter('_rn=1').select('provider_id',F.col('PROVNAME').alias('facility_name'),F.col('CITY').alias('city'),F.col('STATE').alias('state')).withColumn('provider_match_status',F.lit('UNMATCHED'))
facility=providers.unionByName(fallback,allowMissingColumns=True).withColumn('facility_key',F.row_number().over(Window.orderBy('provider_id')).cast('long')).select('facility_key','provider_id','facility_name','city','state','zip_code','ownership_type','certified_beds','provider_type','in_hospital','overall_rating','staffing_rating','provider_processing_date','provider_match_status').cache()
dates=spark.sql("SELECT explode(sequence(DATE '2024-04-01', DATE '2024-06-30', interval 1 day)) AS full_date")
dates=dates.select('full_date',F.date_format('full_date','yyyyMMdd').cast('int').alias('date_key'),F.year('full_date').alias('year'),F.quarter('full_date').alias('quarter'),F.month('full_date').alias('month'),F.date_format('full_date','MMMM').alias('month_name'),F.dayofmonth('full_date').alias('day'),F.date_format('full_date','EEEE').alias('day_of_week'),F.dayofweek('full_date').isin(1,7).alias('is_weekend'))
fact=staff.select('provider_id','work_date','resident_census',*hours).join(F.broadcast(facility.select('provider_id','facility_key','provider_match_status')),'provider_id','left').withColumn('date_key',F.date_format('work_date','yyyyMMdd').cast('int'))
for name,cols in [('total_nursing_hours',cat),('total_employee_hours',emp),('total_contract_hours',ctr)]: fact=fact.withColumn(name,total(cols))
fact=fact.withColumn('hprd',F.when(F.col('resident_census')>0,F.col('total_nursing_hours')/F.col('resident_census'))).withColumn('contract_hours_pct',F.when(F.col('total_nursing_hours')>0,100*F.col('total_contract_hours')/F.col('total_nursing_hours')))
flags={'flag_zero_census':F.col('resident_census')==0,'flag_zero_staffing':(F.col('total_nursing_hours')==0)&(F.col('resident_census')>0),'flag_high_hprd':F.col('hprd')>5.8426,'flag_unmatched_provider':F.col('provider_match_status')=='UNMATCHED'}
for name,expr in flags.items(): fact=fact.withColumn(name,F.coalesce(expr,F.lit(False)))
fact=fact.withColumn('flag_requires_review',any_of([F.col(c) for c in flags])).cache()
metrics=fact.agg(F.count('*').alias('n'),count_if(F.col('facility_key').isNull()).alias('bad_facility'),count_if(F.col('hprd').isNull()).alias('null_hprd'),*[count_if(F.col(c)).alias(c) for c in flags]).first().asDict()
check('Fact row preservation',metrics['n'],summary['n']); check('Facility count baseline',facility.count(),14831,False); check('Date count',dates.count(),91)
check('Invalid facility foreign keys',metrics['bad_facility'],0)
check('Invalid date foreign keys',fact.join(F.broadcast(dates.select('date_key')),'date_key','left_anti').count(),0)
check('Duplicate fact keys',fact.groupBy('facility_key','date_key').count().filter('count > 1').count(),0)
check('Duplicate facility keys',facility.groupBy('facility_key').count().filter('count > 1').count(),0)
check('Undefined HPRD',metrics['null_hprd'],metrics['flag_zero_census'])
for c,n in [('flag_zero_census',320),('flag_zero_staffing',2522),('flag_unmatched_provider',1547),('flag_high_hprd',53968)]: check(c+' baseline',metrics[c],n,False)
report={'timestamp':datetime.now(timezone.utc).isoformat(),'checks':checks,'metrics':metrics,'source_manifest_updated_at':manifest.get('updated_at')}
s3.put_object(Bucket=bucket,Key='quality/validation/glue_validation.json',Body=json.dumps(report,indent=2).encode(),ContentType='application/json')
print(json.dumps(report))
if any(c['status']=='FAIL' for c in checks): raise RuntimeError('Blocking data quality checks failed; see report')
for name,df in [('dim_date',dates),('dim_facility',facility),('fact_daily_staffing',fact)]:
    df.write.mode('overwrite').option('compression','snappy').parquet(base+'silver/'+name+'/')
job.commit()
