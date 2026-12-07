# -*- coding: utf-8 -*-
"""A contact is given its categories in a multi-valued select2 list."""

from imio.directory.policy.testing import IMIO_DIRECTORY_POLICY_FUNCTIONAL_TESTING
from plone import api
from plone.app.testing import setRoles
from plone.app.testing import SITE_OWNER_NAME
from plone.app.testing import SITE_OWNER_PASSWORD
from plone.app.testing import TEST_USER_ID
from plone.testing.zope import Browser

import lxml.html
import transaction
import unittest

WIDGET_NAME = "form.widgets.contact_category.taxonomy_contact_category"
WIDGET_ID = "form-widgets-contact_category-taxonomy_contact_category"
# Two terms of the contact_category taxonomy of imio.directory.core
SHOPS = "cho96vl9ox"  # Commerces et entreprises
AGRICULTURE = "i09jveh714"  # Commerces et entreprises » Agriculture


class TestContactCategoryWidget(unittest.TestCase):
    layer = IMIO_DIRECTORY_POLICY_FUNCTIONAL_TESTING

    def setUp(self):
        portal = self.layer["portal"]
        setRoles(portal, TEST_USER_ID, ["Manager"])
        entity = api.content.create(
            container=portal,
            type="imio.directory.Entity",
            title="Entity",
        )
        self.contact = api.content.create(
            container=entity,
            type="imio.directory.Contact",
            title="Contact",
        )
        self.contact.type = "organization"
        transaction.commit()
        self.browser = Browser(self.layer["app"])
        self.browser.handleErrors = False
        self.browser.addHeader(
            "Authorization", f"Basic {SITE_OWNER_NAME}:{SITE_OWNER_PASSWORD}"
        )
        self.browser.open(f"{self.contact.absolute_url()}/edit")

    def test_categories_are_chosen_in_a_multiple_select2_list(self):
        select = lxml.html.fromstring(self.browser.contents).get_element_by_id(
            WIDGET_ID
        )
        self.assertIn("pat-select2", select.classes)
        self.assertEqual(select.get("multiple"), "multiple")

    def test_a_contact_keeps_the_two_categories_it_is_given(self):
        self.browser.getControl(name=WIDGET_NAME).value = [SHOPS, AGRICULTURE]
        self.browser.getControl(name="form.buttons.save").click()
        transaction.begin()
        self.assertCountEqual(
            self.contact.taxonomy_contact_category, [SHOPS, AGRICULTURE]
        )
