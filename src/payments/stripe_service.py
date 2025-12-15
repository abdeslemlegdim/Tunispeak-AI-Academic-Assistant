"""
Stripe payment integration for TuniSpeak subscriptions.
"""
import stripe
from typing import Dict, Any, Optional
from loguru import logger
from datetime import datetime, timedelta

from ..config import settings
from ..database import User, Subscription, TierPricing, get_session


class StripeService:
    """Service for handling Stripe payments and subscriptions."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize Stripe service."""
        self.api_key = api_key or getattr(settings, 'stripe_secret_key', '')
        if self.api_key:
            stripe.api_key = self.api_key
            logger.info("Stripe service initialized")
        else:
            logger.warning("Stripe API key not configured")
    
    def create_customer(self, user: User) -> Optional[str]:
        """Create Stripe customer for user."""
        try:
            customer = stripe.Customer.create(
                email=user.email,
                name=user.full_name or user.username,
                metadata={
                    "user_id": user.id,
                    "username": user.username
                }
            )
            logger.info(f"Created Stripe customer for user {user.id}: {customer.id}")
            return customer.id
        except Exception as e:
            logger.error(f"Error creating Stripe customer: {e}")
            return None
    
    def create_checkout_session(
        self,
        user: User,
        tier: str,
        billing_period: str = "monthly",
        success_url: str = None,
        cancel_url: str = None
    ) -> Optional[Dict[str, Any]]:
        """Create Stripe checkout session for subscription."""
        try:
            # Get pricing
            db = get_session()
            pricing = db.query(TierPricing).filter_by(tier=tier).first()
            if not pricing:
                return None
            
            # Determine price
            if billing_period == "yearly":
                amount = int(pricing.price_yearly * 100)  # Convert to cents
                price_id = pricing.stripe_price_id_yearly
            else:
                amount = int(pricing.price_monthly * 100)
                price_id = pricing.stripe_price_id_monthly
            
            # Create or get customer
            customer_id = user.subscription.stripe_customer_id if user.subscription else None
            if not customer_id:
                customer_id = self.create_customer(user)
            
            # Create checkout session
            session = stripe.checkout.Session.create(
                customer=customer_id,
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': f"TuniSpeak {pricing.name}",
                            'description': pricing.description,
                        },
                        'unit_amount': amount,
                        'recurring': {
                            'interval': 'year' if billing_period == "yearly" else 'month'
                        }
                    },
                    'quantity': 1,
                }],
                mode='subscription',
                success_url=success_url or 'http://localhost:8000/success?session_id={CHECKOUT_SESSION_ID}',
                cancel_url=cancel_url or 'http://localhost:8000/pricing',
                metadata={
                    "user_id": user.id,
                    "tier": tier,
                    "billing_period": billing_period
                }
            )
            
            logger.info(f"Created checkout session for user {user.id}: {session.id}")
            return {
                "session_id": session.id,
                "url": session.url
            }
            
        except Exception as e:
            logger.error(f"Error creating checkout session: {e}")
            return None
    
    def handle_webhook(self, payload: bytes, sig_header: str) -> bool:
        """Handle Stripe webhook events."""
        try:
            endpoint_secret = getattr(settings, 'stripe_webhook_secret', '')
            event = stripe.Webhook.construct_event(
                payload, sig_header, endpoint_secret
            )
            
            # Handle different event types
            if event['type'] == 'checkout.session.completed':
                self._handle_checkout_completed(event['data']['object'])
            elif event['type'] == 'customer.subscription.updated':
                self._handle_subscription_updated(event['data']['object'])
            elif event['type'] == 'customer.subscription.deleted':
                self._handle_subscription_deleted(event['data']['object'])
            elif event['type'] == 'invoice.payment_failed':
                self._handle_payment_failed(event['data']['object'])
            
            return True
            
        except Exception as e:
            logger.error(f"Webhook error: {e}")
            return False
    
    def _handle_checkout_completed(self, session):
        """Handle successful checkout."""
        try:
            user_id = int(session['metadata']['user_id'])
            tier = session['metadata']['tier']
            
            db = get_session()
            user = db.query(User).filter_by(id=user_id).first()
            if not user:
                return
            
            # Update or create subscription
            if user.subscription:
                subscription = user.subscription
            else:
                subscription = Subscription(user_id=user_id)
                db.add(subscription)
            
            subscription.tier = tier
            subscription.stripe_customer_id = session['customer']
            subscription.stripe_subscription_id = session['subscription']
            subscription.status = 'active'
            subscription.current_period_start = datetime.utcnow()
            subscription.current_period_end = datetime.utcnow() + timedelta(days=30)
            
            db.commit()
            logger.info(f"Activated subscription for user {user_id}: {tier}")
            
        except Exception as e:
            logger.error(f"Error handling checkout: {e}")
    
    def _handle_subscription_updated(self, subscription_data):
        """Handle subscription update."""
        try:
            stripe_sub_id = subscription_data['id']
            
            db = get_session()
            subscription = db.query(Subscription).filter_by(
                stripe_subscription_id=stripe_sub_id
            ).first()
            
            if subscription:
                subscription.status = subscription_data['status']
                subscription.current_period_end = datetime.fromtimestamp(
                    subscription_data['current_period_end']
                )
                db.commit()
                logger.info(f"Updated subscription {stripe_sub_id}")
                
        except Exception as e:
            logger.error(f"Error updating subscription: {e}")
    
    def _handle_subscription_deleted(self, subscription_data):
        """Handle subscription cancellation."""
        try:
            stripe_sub_id = subscription_data['id']
            
            db = get_session()
            subscription = db.query(Subscription).filter_by(
                stripe_subscription_id=stripe_sub_id
            ).first()
            
            if subscription:
                subscription.status = 'cancelled'
                db.commit()
                logger.info(f"Cancelled subscription {stripe_sub_id}")
                
        except Exception as e:
            logger.error(f"Error cancelling subscription: {e}")
    
    def _handle_payment_failed(self, invoice_data):
        """Handle failed payment."""
        try:
            customer_id = invoice_data['customer']
            
            db = get_session()
            subscription = db.query(Subscription).filter_by(
                stripe_customer_id=customer_id
            ).first()
            
            if subscription:
                subscription.status = 'payment_failed'
                db.commit()
                logger.warning(f"Payment failed for subscription {subscription.id}")
                
        except Exception as e:
            logger.error(f"Error handling payment failure: {e}")
    
    def cancel_subscription(self, user: User) -> bool:
        """Cancel user subscription."""
        try:
            if not user.subscription or not user.subscription.stripe_subscription_id:
                return False
            
            stripe.Subscription.delete(user.subscription.stripe_subscription_id)
            
            db = get_session()
            user.subscription.status = 'cancelled'
            db.commit()
            
            logger.info(f"Cancelled subscription for user {user.id}")
            return True
            
        except Exception as e:
            logger.error(f"Error cancelling subscription: {e}")
            return False
    
    def get_customer_portal_url(self, user: User, return_url: str = None) -> Optional[str]:
        """Get Stripe customer portal URL for managing subscription."""
        try:
            if not user.subscription or not user.subscription.stripe_customer_id:
                return None
            
            session = stripe.billing_portal.Session.create(
                customer=user.subscription.stripe_customer_id,
                return_url=return_url or 'http://localhost:8000/dashboard'
            )
            
            return session.url
            
        except Exception as e:
            logger.error(f"Error creating portal session: {e}")
            return None
