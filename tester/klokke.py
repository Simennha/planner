# Tester med faste datoer: nettleseren og databasen tror det er 29. desember 2026
import psycopg2
DAG='2026-12-29'
def frys(b):
    db=psycopg2.connect(host='/var/tmp',port=5499,user='postgres',dbname='postgres'); db.autocommit=True; c=db.cursor()
    c.execute("select pg_get_functiondef(p.oid) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname in ('gp','public') and p.prokind='f' and p.prosrc like '%current_date%'")
    for (f,) in c.fetchall(): c.execute(f.replace('current_date',f"date '{DAG}'"))
    ny=b.new_context
    def med(**k):
        q=ny(**k); q.clock.install(time=DAG+'T10:00:00+01:00'); return q
    b.new_context=med
