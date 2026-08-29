from pydantic import BaseModel, Field
from typing import List, Optional

class LineItemSchema(BaseModel):
    description: Optional[str] = Field(None, description="Description of the item or service")
    quantity: Optional[float] = Field(None, description="Quantity of the item")
    unit_price: Optional[float] = Field(None, description="Unit price before tax")
    amount: Optional[float] = Field(None, description="Total amount for the line item")

class InvoiceSchema(BaseModel):
    vendor_name: str = Field(..., description="Name of the issuer or vendor")
    invoice_date: str = Field(..., description="Date of the invoice in ISO-8601 format (YYYY-MM-DD)")
    tax_registration_number: Optional[str] = Field(None, description="Japanese Qualified Invoice Issuer Registration Number (starts with 'T' followed by 13 digits)")
    total_amount: float = Field(..., description="Total amount including tax")
    total_tax_amount: Optional[float] = Field(None, description="Total tax amount")
    line_items: List[LineItemSchema] = Field(default_factory=list, description="List of individual items on the invoice")
