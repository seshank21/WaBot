"""
Business Modules - Sales and Drip Campaign functions
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import asyncio
import logging

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# SALES MODULE - Product List Message Formatter
# ═══════════════════════════════════════════════════════════════════════════════

def format_product_list_message(
    products: List[Dict[str, Any]],
    header: str = "🛍️ Our Products",
    footer: str = "Reply with the product number to know more!",
    currency: str = "INR"
) -> Dict[str, Any]:
    """
    Format products into a WhatsApp Interactive List Message.
    
    WhatsApp Interactive List allows up to 10 items in the list.
    Each item can have a title, description, and ID.
    
    Args:
        products: List of product dicts with name, description, price, id
        header: Header text for the message
        footer: Footer text
        currency: Currency code
        
    Returns:
        WhatsApp Interactive List Message payload
    """
    # Limit to 10 products (WhatsApp restriction)
    display_products = products[:10]
    
    # Format currency symbol
    currency_symbols = {
        "INR": "₹",
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
    }
    symbol = currency_symbols.get(currency, currency)
    
    # Build list items
    rows = []
    for idx, product in enumerate(display_products, 1):
        price = product.get("price", 0)
        sale_price = product.get("sale_price")
        
        if sale_price:
            price_text = f"{symbol}{sale_price:,.0f} (was {symbol}{price:,.0f})"
        else:
            price_text = f"{symbol}{price:,.0f}"
        
        rows.append({
            "id": str(product.get("id", idx)),
            "title": product.get("name", f"Product {idx}")[:24],  # Max 24 chars
            "description": f"{price_text}\n{product.get('description', '')[:72]}"  # Max 72 chars
        })
    
    # Build the interactive message
    message = {
        "type": "interactive",
        "interactive": {
            "type": "list",
            "header": {
                "type": "text",
                "text": header
            },
            "body": {
                "text": f"We have {len(display_products)} products available. Browse below:"
            },
            "footer": {
                "text": footer
            },
            "action": {
                "button": "View Products",
                "sections": [
                    {
                        "title": "Available Products",
                        "rows": rows
                    }
                ]
            }
        }
    }
    
    return message


def format_product_card(product: Dict[str, Any], currency: str = "INR") -> str:
    """
    Format a single product as a text message with details.
    
    Args:
        product: Product dict
        currency: Currency code
        
    Returns:
        Formatted text message
    """
    currency_symbols = {"INR": "₹", "USD": "$", "EUR": "€", "GBP": "£"}
    symbol = currency_symbols.get(currency, currency)
    
    price = product.get("price", 0)
    sale_price = product.get("sale_price")
    
    lines = [
        f"*{product.get('name', 'Product')}*",
        "",
    ]
    
    if product.get("description"):
        lines.append(product["description"])
        lines.append("")
    
    if sale_price:
        lines.append(f"💰 *{symbol}{sale_price:,.0f}* ~~{symbol}{price:,.0f}~~")
    else:
        lines.append(f"💰 *{symbol}{price:,.0f}*")
    
    if product.get("in_stock"):
        lines.append("✅ In Stock")
    else:
        lines.append("❌ Out of Stock")
    
    if product.get("category"):
        lines.append(f"📁 Category: {product['category']}")
    
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════════
# DRIP CAMPAIGN MODULE - Scheduler and Processor
# ═══════════════════════════════════════════════════════════════════════════════

async def check_drip_enrollments(
    db_session,
    current_time: Optional[datetime] = None
) -> List[Dict[str, Any]]:
    """
    Check for drip campaign enrollments that need to be triggered.
    
    This function is called by a cron job scheduler (e.g., every 5 minutes).
    
    Args:
        db_session: Database session
        current_time: Current time (for testing)
        
    Returns:
        List of enrollments that were processed
    """
    if current_time is None:
        current_time = datetime.now(timezone.utc)
    
    # Query enrollments where next_trigger_at <= now and not completed/paused
    # This is pseudocode - actual implementation depends on ORM
    query = """
        SELECT 
            de.id,
            de.tenant_id,
            de.customer_phone,
            de.campaign_id,
            de.current_step_id,
            ds.message_type,
            ds.message_content,
            ds.template_name,
            ds.step_order,
            ds.delay_hours
        FROM drip_enrollment de
        JOIN drip_step ds ON de.current_step_id = ds.id
        WHERE de.next_trigger_at <= :current_time
          AND de.is_completed = false
          AND de.is_paused = false
        ORDER BY de.next_trigger_at
        LIMIT 100
    """
    
    # In production, execute query and process results
    # For now, return structure showing expected behavior
    processed = []
    
    # Example processing logic:
    # for enrollment in enrollments:
    #     try:
    #         # Send the message
    #         await send_drip_message(
    #             tenant_id=enrollment.tenant_id,
    #             phone=enrollment.customer_phone,
    #             message_type=enrollment.message_type,
    #             content=enrollment.message_content,
    #             template_name=enrollment.template_name
    #         )
    #         
    #         # Get next step
    #         next_step = await get_next_drip_step(
    #             campaign_id=enrollment.campaign_id,
    #             current_order=enrollment.step_order
    #         )
    #         
    #         if next_step:
    #             # Update to next step
    #             await update_enrollment(
    #                 enrollment_id=enrollment.id,
    #                 current_step_id=next_step.id,
    #                 next_trigger_at=current_time + timedelta(hours=next_step.delay_hours)
    #             )
    #         else:
    #             # Campaign complete
    #             await complete_enrollment(enrollment.id)
    #         
    #         processed.append({
    #             "enrollment_id": enrollment.id,
    #             "status": "sent"
    #         })
    #         
    #     except Exception as e:
    #         logger.error(f"Failed to process drip enrollment {enrollment.id}: {e}")
    #         processed.append({
    #             "enrollment_id": enrollment.id,
    #             "status": "failed",
    #             "error": str(e)
    #         })
    
    return processed


async def enroll_in_drip_campaign(
    db_session,
    tenant_id: str,
    customer_phone: str,
    campaign_id: str
) -> Dict[str, Any]:
    """
    Enroll a customer in a drip campaign.
    
    Called when:
    - New contact sends first message (for NEW_CONTACT trigger)
    - Tag is added to conversation (for TAG_ADDED trigger)
    - Flow completes (for FLOW_COMPLETED trigger)
    - Manual enrollment by admin
    
    Args:
        db_session: Database session
        tenant_id: Tenant ID
        customer_phone: Customer's WhatsApp number
        campaign_id: Drip campaign ID to enroll in
        
    Returns:
        Enrollment result
    """
    current_time = datetime.now(timezone.utc)
    
    # Check if already enrolled
    # existing = await db_session.get_enrollment(tenant_id, customer_phone, campaign_id)
    # if existing and not existing.is_completed:
    #     return {"status": "already_enrolled", "enrollment_id": existing.id}
    
    # Get first step of campaign
    # first_step = await db_session.get_first_drip_step(campaign_id)
    # if not first_step:
    #     return {"status": "error", "message": "Campaign has no steps"}
    
    # Create enrollment
    # enrollment = DripEnrollment(
    #     tenant_id=tenant_id,
    #     customer_phone=customer_phone,
    #     campaign_id=campaign_id,
    #     current_step_id=first_step.id,
    #     enrolled_at=current_time,
    #     next_trigger_at=current_time + timedelta(hours=first_step.delay_hours)
    # )
    # await db_session.add(enrollment)
    
    return {
        "status": "enrolled",
        "enrollment_id": "enrollment_id_here",
        "first_message_at": current_time.isoformat()
    }


# ═══════════════════════════════════════════════════════════════════════════════
# ANALYTICS HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def calculate_bot_deflection_rate(
    bot_handled: int,
    human_handled: int
) -> float:
    """
    Calculate bot deflection rate (percentage of chats fully handled by AI).
    
    Deflection Rate = Bot Handled / (Bot Handled + Human Handled) * 100
    
    Args:
        bot_handled: Number of chats handled entirely by bot
        human_handled: Number of chats requiring human intervention
        
    Returns:
        Deflection rate as percentage (0-100)
    """
    total = bot_handled + human_handled
    if total == 0:
        return 0.0
    
    return round((bot_handled / total) * 100, 2)


def format_analytics_summary(analytics: Dict[str, Any]) -> str:
    """
    Format analytics data into a readable summary.
    
    Args:
        analytics: Analytics dict from database
        
    Returns:
        Formatted summary text
    """
    deflection_rate = calculate_bot_deflection_rate(
        analytics.get("bot_handled_chats", 0),
        analytics.get("human_takeovers", 0)
    )
    
    lines = [
        f"📊 *Daily Analytics Summary*",
        f"📅 {analytics.get('date', 'Today')}",
        "",
        f"📨 Messages Sent: {analytics.get('messages_sent', 0):,}",
        f"📩 Messages Received: {analytics.get('messages_received', 0):,}",
        "",
        f"💬 Conversations Started: {analytics.get('conversations_started', 0):,}",
        f"🤖 Bot Deflection Rate: {deflection_rate}%",
        f"👤 Human Takeovers: {analytics.get('human_takeovers', 0):,}",
        "",
        f"🎯 Leads Captured: {analytics.get('leads_captured', 0):,}",
        f"🛒 Orders Created: {analytics.get('orders_created', 0):,}",
    ]
    
    return "\n".join(lines)
