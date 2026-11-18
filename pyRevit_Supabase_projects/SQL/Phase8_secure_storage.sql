-- Step 1: Make the revit-files bucket private
-- Public buckets skip read policies, so anyone with a file URL could download it.
-- Private = every download must pass the storage policies from Phase 7
update storage.buckets set public = false where id = 'revit-files';