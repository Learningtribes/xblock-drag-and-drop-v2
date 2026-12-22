# -*- coding: utf-8 -*-
#
# Copyright (C) 2014-2015 edX
#
# Vendored from xblock-utils/xblockutils/studio_editable_test.py for integration tests.
#
# This software's license gives you freedom; you can copy, convey,
# propagate, redistribute and/or modify this program under the terms of
# the GNU Affero General Public License (AGPL) as published by the Free
# Software Foundation (FSF), either version 3 of the License, or (at your
# option) any later version of the AGPL published by the FSF.

"""Selenium helpers for XBlocks using xblock.utils.studio_editable."""

from selenium.webdriver.support.ui import WebDriverWait

from tests.integration.workbench_selenium import SeleniumXBlockTest


class CommonBaseTest(SeleniumXBlockTest):
    """Shared setup for Studio editor integration tests."""

    def fix_js_environment(self):
        self.browser.execute_script('window.gettext = function(t) { return t; };')
        self.browser.execute_script(
            'window.notifications = [];'
            'window.RuntimeProvider.getRuntime(1).notify = function() {'
            '    window.notifications.push(arguments);'
            '};'
        )

    def dequeue_runtime_notification(self, wait_first=True):
        if wait_first:
            self.wait_for_runtime_notification()
        return self.browser.execute_script('return window.notifications.shift();')

    def wait_for_runtime_notification(self):
        wait = WebDriverWait(self.browser, self.timeout)
        wait.until(lambda driver: driver.execute_script('return window.notifications.length > 0;'))


class StudioEditableBaseTest(CommonBaseTest):
    """Base class for workbench tests of StudioEditableXBlockMixin-based editors."""

    def click_save(self, expect_success=True):
        self.browser.find_element_by_link_text('Save').click()
        notification = self.dequeue_runtime_notification()
        self.assertEqual(notification[0], "save")
        self.assertEqual(notification[1]["state"], "start")
        if expect_success:
            notification = self.dequeue_runtime_notification()
            self.assertEqual(notification[0], "save")
            self.assertEqual(notification[1]["state"], "end")

    def get_element_for_field(self, field_name):
        selector = "li.field[data-field-name={}] .field-data-control".format(field_name)
        return self.browser.find_element_by_css_selector(selector)

    def click_reset_for_field(self, field_name):
        selector = "li.field[data-field-name={}] .setting-clear".format(field_name)
        self.browser.find_element_by_css_selector(selector).click()
