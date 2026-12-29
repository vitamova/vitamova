# App-Studio AWS connection

Use the App-Studio member account in us-east-1. Package the upload with `python3 infra/app-studio/package.py App-Studio-Connection.json` from the repository root. Compare its SHA-256 against the offline job.

Create the app-studio-connection stack with the packaged file. Keep Create on a new account or select Reuse if the GitHub OIDC provider is already present and accepts sts.amazonaws.com. Verify the stack output Status is READY. A mismatched region or account skips resource creation.

The role allows GitHub sessions for the configured numeric owner, repository and actor on infra/app-studio. Protect pushes and workflow edits on this branch. All jobs meeting the AWS trust conditions can assume this validation role, irrespective of the workflow trigger. It grants CloudFormation template validation in us-east-1. User and group assignments remain separate.

After the stack is ready, change infra/app-studio/check.txt with a fresh check identifier and use the exact commit subject `App-Studio / verify`. Verify both jobs passed on the latest commit. An offline pass alone proves no AWS connectivity. No long-lived credentials are required. Deployment roles are separate and require review of their application resources. To revoke access, disable the role trust. Keep the provider if other roles use it.
