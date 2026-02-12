import os
from azure.identity import EnvironmentCredential

required = ["AZURE_CLIENT_ID", "AZURE_TENANT_ID", "AZURE_CLIENT_SECRET"]
missing = [name for name in required if not os.getenv(name)]
if missing:
	raise RuntimeError(
		"Missing required environment variables: " + ", ".join(missing)
	)

cred = EnvironmentCredential()
scope = "https://cognitiveservices.azure.com/.default"
token = cred.get_token(scope)
print(f"Token obtained: {token.token[:50]}...")
print(f"Token expires: {token.expires_on}")
