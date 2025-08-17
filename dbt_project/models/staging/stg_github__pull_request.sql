-- This model cleans and prepares the raw pull request data from GitHub.
-- Each record represents one pull request.

SELECT
    "ID" AS pull_request_id,
    "BASE_REPO_ID" AS repository_id,
    -- "NUMBER" AS pr_number,
    -- "STATE",
    "DRAFT",
    "HEAD_USER_ID" AS author_user_id,
    "CREATED_AT" AS created_at_utc,
    "CLOSED_AT" AS merged_at_utc,
    -- Calculate the time to merge in hours
    DATEDIFF('hour', "CREATED_AT", "CLOSED_AT") AS hours_to_merge
FROM
    {{ source('github', 'pull_request') }}