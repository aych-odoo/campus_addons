from odoo import api, fields, models
from odoo.exceptions import UserError


class MarketListing(models.Model):
    _name = "market.listing"
    _description = "Marketplace Listing"
    _inherit = ["mail.thread"]

    name = fields.Char(string="Title", required=True)
    description = fields.Text()
    price = fields.Float(string="Asking Price", required=True, tracking=True)
    condition = fields.Selection([
        ("new", "New"),
        ("like_new", "Like New"),
        ("used", "Used"),
    ])
    is_negotiable = fields.Boolean(string="Negotiable")
    image = fields.Image(max_width=1024, max_height=1024)
    category_id = fields.Many2one("market.category")
    tag_ids = fields.Many2many("market.tag")
    offer_ids = fields.One2many("market.offer", "listing_id")
    best_offer = fields.Float(compute="_compute_best_offer")
    state = fields.Selection([
        ("available", "Available"),
        ("sold", "Sold"),
        ("cancelled", "Cancelled"),
    ], default="available", readonly=True, tracking=True)
    buyer_id = fields.Many2one("res.users", compute="_compute_sale")
    selling_price = fields.Float(compute="_compute_sale")

    _check_price = models.Constraint(
        "CHECK(price > 0)",
        "The asking price must be strictly positive.",
    )

    @api.depends("offer_ids.price")
    def _compute_best_offer(self):
        for listing in self:
            listing.best_offer = max(listing.offer_ids.mapped("price"), default=0.0)

    @api.depends("offer_ids.state", "offer_ids.buyer_id", "offer_ids.price")
    def _compute_sale(self):
        for listing in self:
            accepted_offer = listing.offer_ids.filtered(lambda offer: offer.state == "accepted")
            listing.buyer_id = accepted_offer.buyer_id
            listing.selling_price = accepted_offer.price

    def action_cancel(self):
        for listing in self:
            if listing.state != "available":
                raise UserError(self.env._("Only available listings can be cancelled."))
            listing.state = "cancelled"
            listing.message_post(body=self.env._("This listing has been cancelled."))
