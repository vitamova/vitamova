# Hobby account connection

This branch is for the connection check only. Until the intended member account is confirmed, leave target.txt absent. The workflow runs local checks and skips all AWS calls. Do not deploy the unbound template.

After account selection, pin MemberAccountId with AllowedValues and Default in connection.json. Confirm the account and us-east-1 before creating the stack. Reuse the GitHub OIDC provider if present. Review the role trust, including the repository, actor ID and exact branch. Limit push access on this branch to trusted operators. This trust applies to jobs meeting those conditions, not only to one workflow file.

After stack creation, confirm Status is READY. Add the same account ID as the only line of infra/hobby/target.txt to run the AWS identity check. A successful login verifies a short-lived session and CloudFormation template validation. It grants no deployment, secret, DNS or database permissions. Grant each app separate release permissions after its resources are identified.

To stop new sessions, remove the role trust in AWS. Before deleting the stack, check whether any later roles rely on its OIDC provider and retain the provider if necessary.
