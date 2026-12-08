import os
import time

from dotenv import load_dotenv
from supabase import create_client
import httpx
from storage3.exceptions import StorageApiError


load_dotenv()

# --- Settings from .env ---
url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")
email_a = os.environ.get("SUPABASE_EMAIL")
password_a = os.environ.get("SUPABASE_PASSWORD")
email_b = os.environ.get("SUPABASE_EMAIL_B")
password_b = os.environ.get("SUPABASE_PASSWORD_B")

# --- Config constants ---
BUCKET_NAME = "revit-files"
FILE_NAME = "racadvancedsampleproject.0001.rvt"
SHORT_LINK_SECONDS = 5

# --- Test 1: User A can make a signed link for their file, then download it ---
client_a = create_client(url, key)
response_a = client_a.auth.sign_in_with_password({"email": email_a, "password": password_a})
user_id_a = response_a.user.id
path_a = f"{user_id_a}/{FILE_NAME}"

signed_a = client_a.storage.from_(BUCKET_NAME).create_signed_url(path_a, 60)
download = httpx.get(signed_a["signedUrl"])
print("Test 1 - status", download.status_code, "| bytes:", len(download.content), "(expected: 200)")


# --- Test 2: User B cannot make a signed link for User A's File ---
client_b = create_client(url, key)
client_b.auth.sign_in_with_password({"email": email_b, "password": password_b})

try:
    signed_b = client_b.storage.from_(BUCKET_NAME).create_signed_url(path_a, 60)
    print("Test 2 - Failed: User B got a link:", signed_b)
except StorageApiError as error:
    print("Test 2 - Blocked as expected:", error)


# --- Test 3: Anonymous user is blocked ---
client_anonymous = create_client(url, key)

try:
    signed_anonymous = client_anonymous.storage.from_(BUCKET_NAME).create_signed_url(path_a, 60)
    print("Test 3 - Failed: Anonymous user got a link:", signed_anonymous)
except StorageApiError as error:
    print("Test 3 - Blocked as expected:", error)


# --- Test 4: A signed link stops working after it expires ---
short_link = client_a.storage.from_(BUCKET_NAME).create_signed_url(path_a, SHORT_LINK_SECONDS)

before = httpx.get(short_link["signedUrl"])
print("Test 4a - before expiry, status", before.status_code, "(expected: 200)")

time.sleep(SHORT_LINK_SECONDS + 1)

after = httpx.get(short_link["signedUrl"])
print("Test 4b - after expiry, status", after.status_code, "(expected: 400)")