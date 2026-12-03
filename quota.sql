CREATE OR REPLACE FUNCTION public.tennis_reserve_request() RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path=public AS $$
BEGIN
 INSERT INTO tennis_api_usage(usage_date,request_count) VALUES ((now() AT TIME ZONE 'UTC')::date,1)
 ON CONFLICT (usage_date) DO UPDATE SET request_count=tennis_api_usage.request_count+1,updated_at=now() WHERE tennis_api_usage.request_count<45;
 RETURN FOUND;
END; $$;
REVOKE ALL ON FUNCTION public.tennis_reserve_request() FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.tennis_reserve_request() TO service_role;
