"""Build the uploadable CloudFormation template. No AWS credentials needed."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
ACCOUNT = "151264899464"
ROLE = "AppStudioConnectionCheck"
BRANCH = "infra/app-studio"
PROVIDER = "token.actions.githubusercontent.com:"


def package():
    text = (ROOT / "connection.json.in").read_text()
    template = json.loads(text.replace("__MEMBER_ACCOUNT__", ACCOUNT))
    role = template["Resources"]["ConnectionCheck"]["Properties"]
    trust, = role["AssumeRolePolicyDocument"]["Statement"]
    permissions, = role["Policies"]
    grant, = permissions["PolicyDocument"]["Statement"]
    expected = {
        "actor_id": "19599436",
        "repository_owner_id": "176821162",
        "repository_id": "256892791",
        "aud": "sts.amazonaws.com",
        "ref": f"refs/heads/{BRANCH}",
        "sub": [
            f"repo:vitamova/vitamova:ref:refs/heads/{BRANCH}",
            f"repo:vitamova@176821162/vitamova@256892791:ref:refs/heads/{BRANCH}",
        ],
    }
    if trust["Condition"] != {"StringEquals": {PROVIDER+k: v for k, v in expected.items()}}:
        raise ValueError("Unexpected OIDC scope")
    if (role["RoleName"] != ROLE or "ManagedPolicyArns" in role or grant != {
        "Action": "cloudformation:ValidateTemplate", "Resource": "*", "Effect": "Allow",
        "Condition": {"StringEquals": {"aws:RequestedRegion": "us-east-1"}},
    }):
        raise ValueError("Unexpected role permissions")
    if template["Parameters"]["MemberAccountId"]["AllowedValues"] != [ACCOUNT]:
        raise ValueError("Account must be pinned")
    return json.dumps(template, indent=2) + "\n"


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(package())
