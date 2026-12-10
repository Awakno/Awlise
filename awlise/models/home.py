from typing import List, Optional

import pydantic


class ChildProps(pydantic.BaseModel):
    """
    A child (convive) object.
    """
    id: Optional[str] = None  # CLI_ID used by the site to switch between children.
    name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    rate: Optional[str] = None  # Pricing category, e.g. "DP TICKET - TR J".
    selected: bool = False  # True for the child currently displayed.


class Home(pydantic.BaseModel):
    """
    A home object.
    """
    establishment: Optional[str] = None
    responsable: Optional[str] = None
    responsable_first_name: Optional[str] = None
    responsable_last_name: Optional[str] = None
    adress: Optional[str] = None
    balance: Optional[tuple[float, str]] = None
    balance_date: Optional[str] = None  # DD/MM/YYYY
    childs: Optional[ChildProps] = None  # Currently selected child (kept for compatibility).
    children: List[ChildProps] = []
