# Google Sign-In Setup

Manual steps to create the Google OAuth 2.0 Web client used by
`POST /api/auth/google` and the `<GoogleSignInButton />` on the frontend.

We use **Google Identity Services (GIS)** ID-token flow. The frontend
receives an ID token (a signed JWT issued by Google), the backend
verifies its signature against Google's public keys and checks `aud ==
GOOGLE_OAUTH_CLIENT_ID`. No OAuth refresh token, no server-side secret
needed for sign-in itself — the client ID is public by design.

## 1. Configure the OAuth consent screen

1. Open https://console.cloud.google.com/apis/credentials/consent
2. Select project **`elephanttrails`** (number 1051595841144).
3. User type → **External**. Click **Create**.
4. Fill the App information page:
   - App name: `Elephant Trails`
   - User support email: your address
   - App logo: optional
   - App domain → Application home page: `http://localhost:3002` for now;
     replace with the production URL once you have one.
   - Developer contact: your address
5. **Scopes** step → click **Save and Continue** without adding anything
   beyond the implicit `openid`, `email`, `profile`. GIS adds those
   automatically; you do not need to declare them here.
6. **Test users** step → add your own Google address (and any teammates
   who'll log in while the app is in **Testing** mode). Until the app is
   moved to **In production**, only listed test users can sign in.
7. **Summary** → **Back to Dashboard**.

## 2. Create the OAuth Web client

1. Open https://console.cloud.google.com/apis/credentials
2. **+ Create Credentials → OAuth client ID**
3. Application type: **Web application**
4. Name: `Elephant Trails Web (local dev)`
5. **Authorised JavaScript origins** — add each environment that will
   render the sign-in button:
   - `http://localhost:3002`  (local dev — current Web port per
     `project_local_ports.md`)
   - Add your production origin(s) later, e.g. `https://elephanttrails.app`.
6. **Authorised redirect URIs** — leave empty. The ID-token flow used by
   the `@react-oauth/google` `<GoogleLogin>` component is implicit; no
   redirect happens.
7. Click **Create**. Copy the **Client ID** (looks like
   `1051595841144-xxxxxxxxxxxxxxxx.apps.googleusercontent.com`).
   You can ignore the client secret — we don't use it.

## 3. Wire the client ID into the apps

Two places need the same value:

```env
# /Users/jv/Documents/MyProjects/ElephantTrails/.env
GOOGLE_OAUTH_CLIENT_ID=1051595841144-xxxxxxxxxxxxxxxx.apps.googleusercontent.com

# /Users/jv/Documents/MyProjects/ElephantTrails/apps/web/.env.local
NEXT_PUBLIC_GOOGLE_CLIENT_ID=1051595841144-xxxxxxxxxxxxxxxx.apps.googleusercontent.com
```

Restart both `uvicorn` and `pnpm dev` after editing.

## 4. Smoke test

1. Open `http://localhost:3002/en/login`.
2. The Google sign-in button should render. Click it.
3. Pick a Google account that's listed as a test user.
4. You should be redirected to `/en/onboarding` (no profile yet) or
   `/en/home` (profile already filled).
5. Backend log shows `POST /api/auth/google 200`. The new user has
   `role=SUSTAINABLE_LIVING_ENTHUSIAST`, `password_hash=NULL`,
   `google_sub=<the Google sub claim>`.

## 5. Going to production (later)

- Add the production origin to **Authorised JavaScript origins**.
- Move the app from **Testing** → **In production** in the consent
  screen. While the scopes are limited to `openid email profile`, this
  does **not** require Google's verification review.
- The same client ID can be reused; or create a separate `Elephant
  Trails Web (prod)` client with only the production origin to keep
  envs clean.
