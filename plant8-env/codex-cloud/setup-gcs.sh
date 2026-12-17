#!/bin/bash
# One-time Cloud Shell setup for the shared cloud Codex login (codex-cloud.py).
# Makes a private bucket, a service account that can only use that bucket,
# and a key file for the cloud environment variable CODEX_STORE_KEY.
# Usage: bash setup-gcs.sh <gcp-project-id>   (created if it does not exist)
set -euo pipefail
P="${1:?project id}"
B="$P-codex-auth"
SA="codex-auth-store"
EMAIL="$SA@$P.iam.gserviceaccount.com"
if ! gcloud projects describe "$P" >/dev/null 2>&1; then
  gcloud projects create "$P" --name="codex-login"
fi
if [ "$(gcloud billing projects describe "$P" --format='value(billingEnabled)')" != "True" ]; then
  ACC=$(gcloud billing accounts list --filter=open=true --format='value(name)')
  if [ "$(echo "$ACC" | grep -c .)" != 1 ]; then
    echo "Link a billing account to $P in the console (Billing), then run this again." >&2; exit 1
  fi
  gcloud billing projects link "$P" --billing-account="$ACC"
fi
gcloud config set project "$P" >/dev/null
gcloud services enable storage.googleapis.com iam.googleapis.com >/dev/null

if ! gcloud storage buckets describe "gs://$B" >/dev/null 2>&1; then
  gcloud storage buckets create "gs://$B" --location=asia-northeast3 \
    --uniform-bucket-level-access --public-access-prevention
fi
# keep old versions 30 days so a bad write can be undone
gcloud storage buckets update "gs://$B" --versioning >/dev/null
cat > /tmp/codex-lifecycle.json <<'J'
{"rule":[{"action":{"type":"Delete"},"condition":{"daysSinceNoncurrentTime":30}}]}
J
gcloud storage buckets update "gs://$B" --lifecycle-file=/tmp/codex-lifecycle.json >/dev/null

gcloud iam service-accounts describe "$EMAIL" >/dev/null 2>&1 || \
  gcloud iam service-accounts create "$SA" --display-name="Claude cloud Codex login store"
# a new service account takes up to a minute to become visible to other services
for i in $(seq 1 12); do
  gcloud storage buckets add-iam-policy-binding "gs://$B" \
    --member="serviceAccount:$EMAIL" --role=roles/storage.objectUser >/dev/null 2>&1 && break
  [ "$i" = 12 ] && { echo "Could not give $EMAIL access to gs://$B" >&2; exit 1; }
  echo "waiting for the new service account to appear ($i/12)"; sleep 10
done

K="$HOME/codex-store-key.json"
if ! gcloud iam service-accounts keys create "$K" --iam-account="$EMAIL"; then
  echo "Key creation was refused (an organization policy may block service account keys)." >&2
  exit 1
fi
base64 -w0 "$K" > "$HOME/codex-store-key.txt"
rm -f "$K"
echo
echo "Done. CODEX_STORE_URI=gs://$B/auth.json  account $EMAIL"
echo "Next: download the key file, then delete it here:"
echo "  cloudshell download ~/codex-store-key.txt && sleep 20 && rm -f ~/codex-store-key.txt"
