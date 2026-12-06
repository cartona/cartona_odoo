import logging

_logger = logging.getLogger(__name__)

_MODULE = 'cartona_odoo'
_PRIVILEGE_XMLID = 'res_groups_privilege_cartona'
_GROUP_XMLIDS = ('group_cartona_user', 'group_cartona_manager')


def migrate(cr, version):
    """Link the Cartona groups to the new Cartona privilege (Odoo 19).

    Odoo 19 replaced res.groups.category_id with privilege_id. The group
    records are noupdate="1", so the module update does not set privilege_id
    on them. Only groups whose privilege_id is still NULL are touched, so
    re-running is a no-op.
    """
    cr.execute(
        """
        SELECT res_id FROM ir_model_data
        WHERE module = %s AND name = %s AND model = 'res.groups.privilege'
        """,
        (_MODULE, _PRIVILEGE_XMLID),
    )
    row = cr.fetchone()
    if not row:
        raise RuntimeError(
            'cartona_odoo.%s not found; cannot link Cartona groups' % _PRIVILEGE_XMLID
        )
    privilege_id = row[0]

    cr.execute(
        """
        UPDATE res_groups g
        SET privilege_id = %s
        FROM ir_model_data d
        WHERE d.model = 'res.groups'
          AND d.res_id = g.id
          AND d.module = %s
          AND d.name IN %s
          AND g.privilege_id IS NULL
        """,
        (privilege_id, _MODULE, _GROUP_XMLIDS),
    )
    _logger.info(
        'Cartona 19.0.2.0.52: linked %s group(s) to privilege id %s',
        cr.rowcount, privilege_id,
    )
