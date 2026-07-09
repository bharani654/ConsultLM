# Release Checklist

Future releases should verify:

- Tests pass.
- Type checks pass.
- Documentation is updated.
- Environment variables are documented.
- No secrets are committed.
- No sensitive consultation data is included in build artifacts.
- Railway `GET /health` passes after deployment.
- Railway has `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, and `FRONTEND_ORIGINS`.
- Vercel has `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, and `VITE_API_BASE_URL`.
- Vercel `VITE_API_BASE_URL` points to the Railway backend URL.
- Supabase Auth redirect/site URLs include the deployed Vercel URL.
