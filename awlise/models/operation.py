from typing import Optional

import pydantic


class Operation(pydantic.BaseModel):
    date: Optional[str] = None  # DD/MM/YY as displayed, None for carry-over lines.
    description: Optional[str] = None
    debit: Optional[float] = None  # Positive amount withdrawn from the account.
    credit: Optional[float] = None  # Positive amount added to the account.
    account: Optional[str] = None  # Account name, e.g. "Avance repas eleves".
