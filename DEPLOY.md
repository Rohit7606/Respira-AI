# Deployment boundaries

Use [local setup](README.md#setup) for demonstrations. Never deploy the permissive fixture server.

The web project uses apps/web on Vercel. The listed API uses Render. Recent default-branch commits have Vercel production deployment records. Preview and Render trigger policies require confirmation before pushing.

For a new isolated synthetic environment, review [the SQL schema](apps/api/schema.sql) and apply it only with authorization. It creates owner-scoped assessments. Existing unowned predictions are excluded. Verify both REST access and database policies using separate disposable accounts before enabling shared use. Revoke anonymous access to legacy tables and review retention, backups and deletion independently. Direct authenticated inserts are possible for an owner's rows, so stored scores cannot serve as tamper-proof evidence.

Run Python 3.12 from apps/api with the pinned dependencies and `uvicorn main:app`. Configure SUPABASE_URL, SUPABASE_ANON_KEY and WEB_ORIGIN on the API. The older SUPABASE_KEY variable also accepts an anonymous key. On Render the origin defaults to https://respira-ai.vercel.app. Use the exact frontend origin with no trailing slash. Optional OPENWEATHERMAP_API_KEY and GEMINI_API_KEY stay server-side. Use HTTPS for remote services. Configure NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_ANON_KEY and NEXT_PUBLIC_API_URL at web build time. Never use a service-role key.

A functioning sign-in screen or Swagger page establishes only page availability. Verify session rejection, two-account isolation, scoring, failed writes and logout in staging. Resolve dataset and historical screenshot permissions before distributing a checkout. No medical use is authorized.

## Availability

Opening the sign-in page requests /health without credentials to start a sleeping API. The browser allows up to 90 seconds for an API call. The [scheduled readiness check](.github/workflows/availability.yml) runs three times a day and can also run manually. It checks the sign-in route and /ready, which loads the model and asks Supabase whether row-level security is enabled for the assessments table. The probe reads no account or visit records. A failure is visible in Actions. Successful checks do not verify account-specific permissions.

[Render Free](https://render.com/docs/free) sleeps after idle periods. [Supabase Free](https://supabase.com/kb/faqs/platform/free-project-pausing) can pause for inactivity. Monitoring cannot guarantee continuous availability. If the database pauses, resume the existing project and rerun the readiness check.
