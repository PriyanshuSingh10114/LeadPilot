-- Only in a dedicated LeadPilot project. Add leadpilot_scheduler to Vault first.
begin;
create extension if not exists pg_cron;
create extension if not exists pg_net;
create extension if not exists supabase_vault;
revoke all on schema cron, net, vault from public, anon, authenticated;
revoke all on all tables in schema cron, net, vault from public, anon, authenticated;
revoke execute on all functions in schema cron, net, vault from public, anon, authenticated;
do $$
begin
 if not exists(select 1 from vault.decrypted_secrets where name='leadpilot_scheduler' and length(decrypted_secret)>=32) then
   raise exception 'Configure the scheduler credential in Vault first';
 end if;
end $$;
select cron.schedule('leadpilot-minute','* * * * *',$job$
 select net.http_post(
  url := 'https://leadpilot-ai-api-three.vercel.app/api/internal/process-jobs',
  headers := jsonb_build_object('Content-Type','application/json','Authorization',
     'Bearer ' || (select decrypted_secret from vault.decrypted_secrets where name='leadpilot_scheduler')),
  body := '{}'::jsonb,
  timeout_milliseconds := 120000
 );
$job$);
commit;

-- As project owner, verify job submission AND response after at least one minute.
select status,start_time,end_time from cron.job_run_details
where jobid=(select jobid from cron.job where jobname='leadpilot-minute')
order by start_time desc limit 5;
select id,status_code,timed_out,created from net._http_response order by created desc limit 5;
