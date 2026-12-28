from unittest.mock import patch

from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestOrderSyncError(TransactionCase):

    def setUp(self):
        super().setUp()
        self.processor = self.env['cartona.order.processor']
        self.order = self.env['sale.order'].create({
            'partner_id': self.env['res.partner'].create({'name': 'Shop'}).id,
        })

    def _writes(self, message):
        SaleOrder = self.env.registry['sale.order']
        with patch.object(SaleOrder, 'write', autospec=True, side_effect=SaleOrder.write) as write:
            self.processor._mark_order_sync_error(self.order, message)
        return write.call_count

    def test_same_error_is_saved_once(self):
        self.assertEqual(self._writes('Lines do not match'), 1)
        self.assertEqual(self.order.cartona_sync_status, 'error')
        self.assertEqual(self.order.cartona_error_message, 'Lines do not match')

        self.assertEqual(self._writes('Lines do not match'), 0)

    def test_new_error_is_saved(self):
        self._writes('Lines do not match')

        self.assertEqual(self._writes('Validated delivery'), 1)
        self.assertEqual(self.order.cartona_error_message, 'Validated delivery')

    def test_error_is_saved_again_after_a_sync(self):
        self._writes('Lines do not match')
        self.order.cartona_sync_status = 'synced'

        self.assertEqual(self._writes('Lines do not match'), 1)
        self.assertEqual(self.order.cartona_sync_status, 'error')
