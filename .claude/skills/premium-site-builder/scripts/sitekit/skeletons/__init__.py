# -*- coding: utf-8 -*-
"""Six independent skeletons. Each owns its DOM (module) and its CSS (<name>.css)."""
from .folio import Folio
from .journal import Journal
from .ledger import Ledger
from .marquee import Marquee
from .rail import Rail
from .theater import Theater

SKELETONS = {k.NAME: k for k in (Theater, Rail, Journal, Ledger, Marquee, Folio)}
