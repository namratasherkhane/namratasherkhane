"""Lightweight adapter over Microsoft Foundry chat completions.

Prefers the official azure-ai-inference client when installed. Falls back
to a plain HTTPS call that mimics the OpenAI-compatible chat completions
contract many Foundry endpoints expose. Adjust the endpoint path if your
Foundry instance differs.
"""
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
import json
import requests

try:  # optional, used when available
    from azure.ai.inference import ChatCompletionsClient
    from azure.ai.inference.models import ChatCompletionsOptions
    from azure.core.credentials import AzureKeyCredential
except ImportError:  # pragma: no cover - optional dependency
    ChatCompletionsClient = None
    ChatCompletionsOptions = None
    AzureKeyCredential = None

try:  # optional, used for DefaultAzureCredential
    from azure.identity import DefaultAzureCredential
except ImportError:  # pragma: no cover - optional dependency
    DefaultAzureCredential = None


@dataclass
class ChatResponse:
    content: str
    raw: Any


class FoundryChatClient:
    def __init__(
        self,
        *,
        endpoint: str,
        api_key: Optional[str],
        model: str,
        temperature: float = 0.7,
        max_output_tokens: int = 512,
        use_default_credential: bool = False,
        scope: str = "https://cognitiveservices.azure.com/.default",
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens
        self.use_default_credential = use_default_credential
        self.scope = scope

        self._credential = None
        if self.use_default_credential and DefaultAzureCredential:
            self._credential = DefaultAzureCredential(exclude_interactive_browser_credential=True)

        credential_obj = None
        if self.use_default_credential and self._credential:
            credential_obj = self._credential
        elif AzureKeyCredential and self.api_key:
            credential_obj = AzureKeyCredential(self.api_key)

        self._client = None
        if ChatCompletionsClient and credential_obj:
            self._client = ChatCompletionsClient(
                endpoint=self.endpoint,
                credential=credential_obj,
            )

    def chat(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict[str, Any]]] = None,
    ) -> ChatResponse:
        """Send a chat completion request to Foundry.

        Args:
            messages: A list of {"role": str, "content": str} dicts.
            tools: Optional OpenAI-compatible tool definitions.
        """
        import os
        if os.getenv("DEMO_MODE"):
            # Extract platform from user message
            platform = "linkedin"  # default
            if messages and len(messages) > 0:
                for msg in messages:
                    if msg.get("role") == "user" and "Platform:" in msg.get("content", ""):
                        content = msg.get("content", "")
                        for line in content.split("\n"):
                            if "Platform:" in line:
                                platform = line.split("Platform:")[1].strip().lower()
                                break
            return self._demo_response(platform)

        if self._client and ChatCompletionsOptions:
            options = ChatCompletionsOptions(
                messages=messages,  # type: ignore[arg-type]
                temperature=self.temperature,
                max_tokens=self.max_output_tokens,
                tools=tools,
                tool_choice="auto" if tools else None,
            )
            result = self._client.get_chat_completions(
                model=self.model,
                messages=options.messages,
                temperature=options.temperature,
                max_tokens=options.max_tokens,
                tools=tools,
                tool_choice=options.tool_choice,
            )
            choice = result.choices[0]
            content = choice.message.content or ""
            return ChatResponse(content=content, raw=result)

        # Fallback: raw HTTP call. Adjust path to match your Foundry deployment.
        url = f"{self.endpoint}/chat/completions"
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_output_tokens,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        headers = {"Content-Type": "application/json"}
        headers.update(self._auth_headers())
        response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=60)
        response.raise_for_status()
        data = response.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return ChatResponse(content=content, raw=data)

    def _auth_headers(self) -> Dict[str, str]:
        """Build auth headers based on available credentials."""
        if self.use_default_credential:
            if not self._credential:
                raise ValueError("DefaultAzureCredential is requested but azure-identity is not installed.")
            token = self._credential.get_token(self.scope)
            return {"Authorization": f"Bearer {token.token}"}

        if self.api_key:
            return {"api-key": self.api_key}

        raise ValueError("No authentication method available. Provide api key or enable DefaultAzureCredential.")

    def _demo_response(self, platform: str = "linkedin") -> ChatResponse:
        """Return a demo response for testing DefaultAzureCredential without real Foundry."""
        
        if platform == "instagram":
            content = """
## Instagram Post

**Rationale:** Warm, conversational tone with emoji and hashtags to drive engagement on visually-focused platform.

---

### Primary Draft

Festival season, meet flexible EMI. No stress, no surprises—just smart financing for memories that matter. ✨

Check your rate in 2 mins. Link in bio.

#LoansForLife #FestivalReady #SmartMoney #ResponsibleCredit

---

### Variant 1 (Aspirational)
Your dream festival is calling. We've got the financing to match your vibes. Same-day decisions, zero drama. 💰

Ready? Tap the link 🔗

#PersonalLoans #FestivalForce #FinancialFreedom

### Variant 2 (Social proof)
Thousands celebrating smarter this festival with our loans. Transparent fees, real rates, real people.

Join us → [link]

#CommunityFirst #Loans #FestivalFantastic

---

### Compliance Checklist
- ✅ Conversational tone (not high-pressure)
- ✅ No guaranteed approvals language
- ✅ 2-3 lines + 4 hashtags (Instagram best practice)
        """
        elif platform == "x":
            content = """
## X (Twitter) Post

**Rationale:** Concise, punchy message under 260 chars with compelling CTA and single hashtag.

---

### Primary Draft

Festival shopping shouldn't drain your wallet. Get a personal loan with same-day decisions & transparent rates. No hidden charges. Check eligibility now → [link] #SmartFinance

[254 characters]

---

### Variant 1 (Direct CTA)
Celebrate the festival season without the financial hangover. Flexible loans, clear fees, instant decisions. See your rate: [link] #LoansForLife

[242 characters]

### Variant 2 (Value-focused)
Spread your festival expenses smartly. We do transparent rates & fast decisions so you can focus on fun. #PersonalLoans

[195 characters]

---

### Compliance Checklist
- ✅ Under 260 characters (X limit)
- ✅ Single hashtag (signal, not noise)
- ✅ Clear CTA with link placeholder
        """
        else:  # default to linkedin
            content = """
## LinkedIn Post

**Rationale:** Highlight flexible financing during festival shopping season with trust-building language.

---

### Primary Draft

Festival shopping shouldn't mean financial stress. Our personal loans let you enjoy the season guilt-free—same-day decisions, transparent fees, no surprises.

Ready to celebrate smart? Check your rate in under 2 minutes.

#Loans #FinancialFreedom #FestivalReady

---

### Variant 1 (Educational tone)
Looking to manage festival expenses? Learn how flexible EMI options let you spread costs over time—with clear rates and zero hidden charges.

Start eligibility check now.

#PersonalLoans #SmartFinance #MoneyTips

### Variant 2 (Conversational)
Budget-friendly festival vibes incoming ✨ Our loans make it easier to celebrate without the debt hangover. Same-day decision, transparent process.

Get started → [link]

#FestivalForce #ResponsibleCredit

---

### Compliance Checklist
- ✅ No guaranteed approvals ("Check your rate", "eligible applicants")
- ✅ Transparent fee mention ("no hidden charges")
- ✅ Educational angle included (variant 1)
        """
        
        return ChatResponse(content=content, raw={})

