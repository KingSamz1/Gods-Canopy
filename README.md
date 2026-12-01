# God's Canopy Fundraising & Pledge Management

A Streamlit app for the Seguku Expansion Project.

## Features

- Public pledge form: name, phone, pledge amount, preferred Mobile Money channel, optional message.
- Supabase PostgreSQL storage for persistent online records.
- Private admin dashboard protected by a password.
- Record multiple payments against one pledge (including partial payments).
- Automatically calculate pledged, received, and outstanding totals.
- CSV exports for the pledge register and payment history.

**Important:** Submitting a pledge does not mean payment has been received. An administrator records a payment only after checking the Mobile Money confirmation.

## Project files

- `app.py` — Streamlit application
- `schema.sql` — database setup
- `requirements.txt` — Python dependencies
- `.streamlit/secrets.toml.example` — example configuration

## Step 1 — Create Supabase database

1. Visit https://supabase.com and create a project.
2. Open **SQL Editor** in your Supabase project.
3. Open `schema.sql`, copy all its contents, paste into SQL Editor and click **Run**.
4. In **Project Settings → API** (or API Keys), copy the Project URL and the **service_role / secret key**.
5. Keep the service role key private. Never publish it in GitHub or share it with supporters.

The tables have Row Level Security enabled and no public policies. The app accesses them server-side using the secret service-role key. Keep that key only in Streamlit secrets.

## Step 2 — Configure locally

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create a virtual environment:

   Linux:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

   Windows:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

4. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
5. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.
6. Edit `secrets.toml` and enter your Supabase Project URL, service-role key, and a strong unique admin password.
7. Run:
   ```bash
   streamlit run app.py
   ```

The local app normally opens at `http://localhost:8501`.

## Step 3 — Publish online with Streamlit Community Cloud

1. Create/sign in to GitHub.
2. Create a **private** GitHub repository for this app.
3. Upload `app.py`, `requirements.txt`, `schema.sql`, and `README.md`.
4. Do **not** upload `.streamlit/secrets.toml`. It contains private credentials. The `.gitignore` file excludes it.
5. Visit https://share.streamlit.io and connect GitHub.
6. Choose **Create app**, select your repository, branch `main`, and entrypoint `app.py`.
7. In **Advanced settings → Secrets**, paste the contents of your local `secrets.toml` (with the real values).
8. Deploy. Streamlit will provide a public `*.streamlit.app` URL to share with supporters.

Official guides:
- https://docs.streamlit.io/deploy/streamlit-community-cloud
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management

## Step 4 — Daily operation

### Supporter
- Opens the public link.
- Enters their name, phone and pledge amount.
- Submits the pledge.
- Sends their contribution to one of the displayed numbers:
  - MTN: 0784734615
  - Airtel: 0730457113

### Administrator
- Opens the same app and selects **Admin dashboard**.
- Signs in with the admin password.
- Finds the supporter under **Record a payment**.
- Enters the actual amount received, payment channel, transaction reference and payment date.
- Saves the payment.
- The dashboard recalculates the received total and outstanding balance.
- Downloads CSV reports when needed.

A supporter can make several partial payments against one pledge. Each payment is recorded as a separate row.

## Security and operational notes

- Use a long, unique admin password and do not share it with supporters.
- Keep the Supabase service-role key secret. It bypasses Row Level Security and must never be exposed in browser-side code or public GitHub files.
- Only the administrator should enter verified payments.
- Do not ask for or store a Mobile Money PIN.
- The app currently records payments manually; it does not automatically verify MTN/Airtel transactions or initiate Mobile Money transfers.
- Back up the Supabase database regularly.
- For a larger campaign, add individual admin accounts, audit logs, spam protection, and automated payment-provider integration.

## Customisation

Update the contact numbers and campaign text near the top of `app.py` if the campaign details change.
