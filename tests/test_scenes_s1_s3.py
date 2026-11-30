"""The S1 to S3 drafts stay dormant, within budget and faithful to the screenplay."""

import check_scenes_s1_s3 as scenes_audit


def test_scenes_s1_s3_authoring_and_budget():
    assert scenes_audit.main() == 0
