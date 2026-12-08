-- =========================================================
-- Phase 8: Secure Storage
-- Goal: private bucket, expiring signed links, store paths (not URLs)
-- =========================================================


-- Step 1: Make the revit-files bucket private
-- Public buckets skip read policies, so anyone with a file URL could download it.
-- Private = every download must pass the storage policies from Phase 7.
update storage.buckets set public = false where id = 'revit-files';


-- Step 2: Confirm the old public link is dead (done in the browser, no SQL)
-- Result: {"statusCode":"404","error":"Bucket not found"}
-- The error reveals nothing about whether the file exists.


-- Step 3: Script change (done in revit_file_upload.py, no SQL)
-- The upload script now saves the storage PATH in revit_models.storage_path
-- and uses create_signed_url(path, seconds) for a temporary download link.
-- Rule: store the address, hand out temporary passes.


-- Step 4A: Look before changing anything
-- SELECT first so you see exactly what an UPDATE or DELETE will touch.
select id, storage_path, last_updated
from revit_models
order by last_updated;


-- Step 4B: Convert the old public URL (inside User A's folder) to a storage path
-- Preview: must return exactly 1 row (Nov 15)
select id, storage_path, last_updated
from revit_models
where storage_path like 'https://%c90b9265%';

-- Update: replace(column, 'find this', 'replace with') -> '' deletes the URL start
-- The WHERE is copied from the tested preview so only the same row changes.
update revit_models
set storage_path = replace(storage_path, 'https://ebjubckorimndeiiqmbv.supabase.co/storage/v1/object/public/revit-files/','')
where storage_path like 'https://%c90b9265%';

-- Step 4C: Delete rows that point to missing files or the bucket root
-- models/test.rvt = no file ever uploaded; root files fail the per-user storage policy
-- and are removed in Step 5. Real CDEs would archive instead (Phase 9 audit trail).
-- Preview: must return exactly 3 rows (Oct 31, Nov 5, Nov 6)
delete from revit_models
where storage_path like 'https://%'
   or storage_path = 'models/test.rvt';

-- Step 5: Deleted the old root .rvt in the dashboard (Storage -> revit-files)
-- Done in the dashboard, not SQL: deleting from storage.objects removes the record
-- but can leave the file bytes behind. Root files fail the per-user policy anyway.