from odoo import fields, models


class MarketOffer(models.Model):
    _name = "market.offer"
    _description = "Marketplace Offer"
    _order = "price desc"

    buyer_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user)
    price = fields.Float(required=True)
    listing_id = fields.Many2one("market.listing", required=True)

    _check_price = models.Constraint(
        "CHECK(price > 0)",
        "The offer price must be strictly positive.",
    )
