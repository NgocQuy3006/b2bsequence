# -*- coding: utf-8 -*-
# Author: Lã Tuấn Kiệt
# Copyright © 2017 B2B Technology
# Part of Odoo. See LICENSE file for full copyright and licensing details.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import datetime, timedelta, date
import logging

from odoo import api, fields, models, _
from dateutil.rrule import rrule  # (rrule, YEARLY, MONTHLY, DAILY)
from dateutil.relativedelta import relativedelta

_logger = logging.getLogger(__name__)


class IrSequence(models.Model):
    """Sequence model.

    The sequence model allows to define and use so-called sequence objects.
    Such objects are used to generate unique identifiers in a transaction-safe
    way.

    """

    _inherit = "ir.sequence"

    unit_of_time = fields.Selection(
        [("1", "Yearly"), ("2", "Monthly"), ("3", "Daily")],
        string="Duration Time",
        default="2",
    )
    duration_step = fields.Integer("Duration Step", required=True, default=1)
    len_of_year = fields.Integer(
        string="Periods per Fiscal Year",
        required=True,
        default=12,
        help="Number of period per fiscal year",
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Create one or multiple sequences.
        Override base method to normalize 'unit_of_time'.
        """
        for vals in vals_list:
            if vals.get("unit_of_time"):
                vals["unit_of_time"] = "2"  # giữ nguyên logic cũ

        seqs = super(IrSequence, self).create(vals_list)
        return seqs

    def _create_date_range_seq(self, dt):
        """Override Methods"""
        if not isinstance(dt, (date, datetime)):
            dt = fields.Date.from_string(dt)
        # year = fields.Date.from_string(dt).strftime('%Y')
        fy = dt.year
        date_from = "{}-01-01".format(fy)
        date_to = "{}-12-31".format(fy)
        if self.unit_of_time == "2":
            month = dt.month
            if month >= 12:
                dd = datetime.strptime("{}-{:02d}-31".format(fy, month), "%Y-%m-%d")
            else:
                dd = datetime.strptime("{}-{:02d}-01".format(fy, month + 1), "%Y-%m-%d")
                +timedelta(days=-1)
            date_from = "{}-{:02d}-01".format(fy, month)
            date_to = dd.strftime("%Y-%m-%d")
        if self.unit_of_time == "3":
            date_from = date_to = dt

        date_range = self.env["ir.sequence.date_range"].search(
            [
                ("sequence_id", "=", self.id),
                ("date_from", ">=", dt),
                ("date_from", "<=", date_to),
            ],
            order="date_from desc",
            limit=1,
        )
        if date_range:
            date_to = date_range.date_from + timedelta(days=-1)
        date_range = self.env["ir.sequence.date_range"].search(
            [
                ("sequence_id", "=", self.id),
                ("date_to", ">=", date_from),
                ("date_to", "<=", dt),
            ],
            order="date_to desc",
            limit=1,
        )
        if date_range:
            date_from = date_range.date_to + timedelta(days=1)

        seq_date_range = (
            self.env["ir.sequence.date_range"]
            .sudo()
            .create(
                {
                    "date_from": date_from,
                    "date_to": date_to,
                    "fiscal_year": str(fy),
                    "sequence_id": self.id,
                }
            )
        )
        return seq_date_range

    @api.onchange("use_date_range")
    def _onchange_use_date_range(self):
        value = {
            "unit_of_time": "2",
            "duration_step": 1,
            "len_of_year": 12,
        }
        if self.use_date_range and not self.unit_of_time:
            self.update(value)

    @api.onchange("unit_of_time")
    def _onchange_unit_of_time(self):
        if self.unit_of_time == "1":
            self.update(
                {
                    "duration_step": 1,
                    "len_of_year": 1,
                }
            )
        elif self.unit_of_time == "2":
            self.update(
                {
                    "duration_step": 1,
                    "len_of_year": 12,
                }
            )
        else:
            self.update(
                {
                    "duration_step": 1,
                    "len_of_year": 365,
                }
            )

    def _compute_sequence_date_ranges(self, fiscal_year):
        for seq in self:
            if not seq.use_date_range:
                continue
            date_start = "{}-01-01".format(fiscal_year)
            count = seq.len_of_year
            if seq.unit_of_time == "3":
                count = (int(fiscal_year) % 4) and 365 or 366

            vals = rrule(
                freq=seq.unit_of_time,
                interval=seq.duration_count,
                dtstart=fields.Date.from_string(date_start),
                count=count + 1,
            )
            vals = list(vals)
            for idx, dt_start in enumerate(vals[:-1]):
                # date_start = fields.Date.to_string(dt_start.date())
                date_start = dt_start.date()
                # always remove 1 day for the date_end since range limits are inclusive
                date_end = vals[idx + 1].date() - relativedelta(days=1)
                # date_end = fields.Date.to_string(dt_end)
                self.env["ir.sequence.date_range"].sudo().create(
                    {
                        "date_from": date_start,
                        "date_to": date_end,
                        "fiscal_year": fiscal_year,
                        "sequence_id": seq.id,
                    }
                )


class IrSequenceDateRange(models.Model):
    _inherit = "ir.sequence.date_range"

    fiscal_year = fields.Char("Fiscal Year", size=12)

    @api.onchange("fiscal_year")
    def _verify_valid_year(self):
        """Kiem tra gia tri nhap vao phai la kieu so"""
        if self.fiscal_year and not self.fiscal_year.isdigit():
            return {
                "warning": {
                    "title": "Incorrect Fiscal Year",
                    "message": "The fiscal year value is incorrect. \
                        Please, enter number only.",
                },
            }
