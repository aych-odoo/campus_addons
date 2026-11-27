from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class MarketOffer(models.Model):
    _name = "market.offer"
    _description = "Marketplace Offer"
    _order = "price desc"

    buyer_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user)
    price = fields.Float(required=True)
    listing_id = fields.Many2one("market.listing", required=True)
    state = fields.Selection([
        ("accepted", "Accepted"),
        ("refused", "Refused"),
    ], readonly=True)

    _check_price = models.Constraint(
        "CHECK(price > 0)",
        "The offer price must be strictly positive.",
    )

    @api.constrains("buyer_id", "listing_id")
    def _check_not_own_listing(self):
        for offer in self:
            if offer.buyer_id == offer.listing_id.create_uid:
                raise ValidationError(self.env._("You cannot make an offer on your own listing."))

    @api.constrains("price", "listing_id")
    def _check_asking_price(self):
        for offer in self:
            if not offer.listing_id.is_negotiable and offer.price < offer.listing_id.price:
                raise ValidationError(self.env._("This listing is not negotiable: the offer must be at least the asking price."))

    def action_accept(self):
        for offer in self:
            if offer.listing_id.state != "available":
                raise UserError(self.env._("Only available listings can be sold."))
            offer.state = "accepted"
            offer.listing_id.state = "sold"
            offer.listing_id.message_post(body=self.env._(
                "Sold to %(buyer)s for %(price)s.",
                buyer=offer.buyer_id.name,
                price=offer.price,
            ))

    def action_refuse(self):
        self.state = "refused"
