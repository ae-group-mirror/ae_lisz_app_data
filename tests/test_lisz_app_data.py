""" INCOMPLETE unit tests for lisz_app_data portion of ae namespace """
from typing import Tuple, Optional, Callable, cast

from ae.gui_app import id_of_flow, MainAppBase
from ae.lisz_app_data import check_item_id, LiszDataMixin, FLOW_PATH_ROOT_ID, FLOW_PATH_TEXT_SEP


class AppTest(MainAppBase, LiszDataMixin):
    """ app test class """

    def refresh_node_widgets(self):
        """ redraw widgets for each item of the current node. """
        pass

    def init_app(self, **kwargs) -> Tuple[Optional[Callable], Optional[Callable]]:
        """

        :param kwargs:
        :return:
        """
        return None, None


class TestHelperFunctions:
    def test_check_item_id(self):
        assert not check_item_id(cast(str, None))
        assert not check_item_id('')
        assert not check_item_id(FLOW_PATH_ROOT_ID)
        assert not check_item_id(FLOW_PATH_TEXT_SEP)
        assert check_item_id(FLOW_PATH_ROOT_ID + 'x')
        assert not check_item_id(FLOW_PATH_TEXT_SEP + 'x')
        assert check_item_id('test_tst')


class TestLiszDataMixin:
    def test_instantiation(self):
        app = AppTest()
        assert app

    def test_flow_key_text_with_any_action(self):
        app = AppTest()
        flow_id = id_of_flow('action', 'obj')
        assert app.flow_key_text(flow_id, False) == (f".{flow_id}" if app.debug_level else "")

    def test_flow_key_text_with_focus_action(self):
        app = AppTest()
        key = 'tst_key'
        tid = 'tst_id'
        flow_id = id_of_flow('focus', 'obj', key)

        app.current_node_items = list()
        assert key[:3] in app.flow_key_text(flow_id, False)
        assert key[:6] in app.flow_key_text(flow_id, True)

        app.current_node_items = [dict(id=tid)]
        assert key[:5] in app.flow_key_text(flow_id, False)
        assert key[:6] in app.flow_key_text(flow_id, True)

        app.current_node_items.append(dict(id=key + "1"))
        assert key in app.flow_key_text(flow_id, False)
        assert key in app.flow_key_text(flow_id, True)

    def test_find_item_index(self):
        app = AppTest()
        tid = 'tst_id'
        app.current_node_items = [dict(id=tid)]

        assert app.find_item_index(tid) == 0
        assert app.find_item_index('unknown_id') == -1

    def test_toggle_item_sel(self):
        app = AppTest()
        tid = 'tst_id'
        app.current_node_items = [dict(id=tid)]

        assert 'sel' not in app.current_node_items[0]
        app.toggle_item_sel(0)
        assert 'sel' in app.current_node_items[0]
        assert app.current_node_items[0]['sel'] == 1

        app.toggle_item_sel(0)
        assert 'sel' not in app.current_node_items[0]
