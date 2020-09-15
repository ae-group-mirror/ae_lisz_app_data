""" INCOMPLETE unit tests for lisz_app_data portion of ae namespace """
import os
from typing import Tuple, Optional, Callable, cast
import pytest

from ae.gui_app import id_of_flow, MainAppBase
from ae.lisz_app_data import check_item_id, LiszDataMixin, FLOW_PATH_ROOT_ID, FLOW_PATH_TEXT_SEP, correct_item_id


class AppTest(MainAppBase, LiszDataMixin):
    """ app test class """

    def refresh_node_widgets(self):
        """ redraw widgets for each item of the current node. """
        pass

    def on_app_init(self):
        """ initialize needed app instance attributes with empty test default values. """
        self.root_node = list()
        self.current_node_items = self.root_node
        self.filtered_indexes = list()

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

    def test_correct_item_id(self):
        assert correct_item_id("") == ""
        assert correct_item_id("* tst") == "tst"
        assert correct_item_id("\t*\tid to test") == "id to test"
        assert correct_item_id(FLOW_PATH_ROOT_ID) != ""
        assert correct_item_id(FLOW_PATH_ROOT_ID) != FLOW_PATH_ROOT_ID
        assert FLOW_PATH_TEXT_SEP not in correct_item_id(FLOW_PATH_TEXT_SEP)
        assert FLOW_PATH_TEXT_SEP not in correct_item_id("abc" + FLOW_PATH_TEXT_SEP + "tst")
        assert correct_item_id(FLOW_PATH_TEXT_SEP) != ""
        assert correct_item_id(FLOW_PATH_TEXT_SEP) != FLOW_PATH_TEXT_SEP


class TestLiszDataMixin:
    def test_instantiation(self, restore_app_env):
        app = AppTest()
        assert app

    def test_add_item(self, restore_app_env):
        app = AppTest()
        assert not app.current_node_items

        assert app.add_item(dict(id='3')) == ""
        assert app.add_item(dict(id='6')) == ""
        assert app.add_item(dict(id='9', node=[dict(id='12')])) == ""

        assert app.current_node_items == [dict(id='9', node=[dict(id='12')]), dict(id='6'), dict(id='3')]

    def test_add_items(self, restore_app_env):
        app = AppTest()
        assert not app.current_node_items

        assert app.add_items([dict(id='3'), dict(id='6'), dict(id='9', node=[dict(id='12')])]) == ""
        assert app.current_node_items == [dict(id='9', node=[dict(id='12')]), dict(id='6'), dict(id='3')]

        err_msg = app.add_items([dict(id='3')])
        assert err_msg
        assert '\n' not in err_msg

        err_msg = app.add_items([dict(id='3'), dict(id='3')])
        assert err_msg
        assert '\n' in err_msg

    @pytest.mark.parametrize("tst_node,expected", [
        (
            [dict(id='3', node=[
                dict(id='15', sel=1), dict(id='18'), dict(id='1s', node=[
                    dict(id='zzz'),
                ])
            ]), dict(id='x')
             ],
            [dict(id='3', node=[
                dict(id='15', sel=1), dict(id='18', sel=1), dict(id='1s', node=[
                    dict(id='zzz', sel=1),
                ])
            ]), dict(id='x', sel=1)
             ]
        )])
    def test_change_sub_node_sel_on(self, tst_node, expected):
        app = AppTest()
        app.change_sub_node_sel(tst_node, True)
        assert tst_node == expected

    @pytest.mark.parametrize("tst_node,expected", [
        (
            [dict(id='3', node=[
                dict(id='15', sel=1), dict(id='18'), dict(id='1s', node=[
                    dict(id='zzz'),
                ])
            ]), dict(id='x')
             ],
            [dict(id='3', node=[
                dict(id='15'), dict(id='18'), dict(id='1s', node=[
                    dict(id='zzz'),
                ])
            ]), dict(id='x')
             ]
        )])
    def test_change_sub_node_sel_off(self, tst_node, expected):
        app = AppTest()
        app.change_sub_node_sel(tst_node, False)
        assert tst_node == expected

    def test_delete_item_leaf(self, restore_app_env):
        app = AppTest()
        app.current_node_items = [dict(id='3'), dict(id='6'), dict(id='9'), ]
        app.delete_item('6')
        assert app.current_node_items == [dict(id='3'), dict(id='9'), ]

    def test_current_item_or_node_from_literal(self, restore_app_env):
        app = AppTest()

        assert app.current_item_or_node_from_literal("tst") == [dict(id="tst")]
        assert app.current_item_or_node_from_literal("tst\ntst2") == [{'id': 'tst'}, {'id': 'tst2'}]
        assert app.current_item_or_node_from_literal("tst\rtst2") == [{'id': 'tst'}, {'id': 'tst2'}]
        assert app.current_item_or_node_from_literal("tst\r\ntst2") == [{'id': 'tst'}, {'id': 'tst2'}]

        assert app.current_item_or_node_from_literal("{}") == [{}]
        assert app.current_item_or_node_from_literal("{'id': '3'}") == [{'id': '3'}]
        assert app.current_item_or_node_from_literal(repr(dict(id='a'))) == [{'id': 'a'}]

        assert app.current_item_or_node_from_literal("[]") == []
        assert app.current_item_or_node_from_literal("[{'id': '3'}]") == [{'id': '3'}]
        assert app.current_item_or_node_from_literal(repr([dict(id='a')])) == [{'id': 'a'}]

    def test_current_item_or_node_literal(self, restore_app_env):
        app = AppTest()
        app.current_node_items = [dict(id='3'), dict(id='6'), dict(id='9', node=[dict(id=12)]), ]

        assert app.current_item_or_node_literal().startswith('[')

        app.change_flow(id_of_flow('focus', 'item', '6'))
        assert app.current_item_or_node_literal() == '6'

        app.change_flow(id_of_flow('focus', 'item', '9'))
        assert app.current_item_or_node_literal().startswith('{')

    def test_delete_item_node(self, restore_app_env):
        app = AppTest()
        app.current_node_items = [dict(id='3'), dict(id='6', node=[dict(id='99'), ]), dict(id='9'), ]
        app.delete_item('6', True)
        assert app.current_node_items == [dict(id='3'), dict(id='6'), dict(id='9'), ]

    def test_edit_validate_add_new_cancel(self, restore_app_env):
        app = AppTest()
        assert app.edit_validate(-1, '') == ""
        assert len(app.current_node_items) == 0

        assert app.edit_validate(-1, '* ') == ""
        assert len(app.current_node_items) == 0

        assert app.edit_validate(-1, '\t- ') == ""
        assert len(app.current_node_items) == 0

        assert app.edit_validate(-1, ' \t-\t \t') == ""
        assert len(app.current_node_items) == 0

    def test_edit_validate_add_new_corrected(self, restore_app_env):
        app = AppTest()
        assert app.edit_validate(-1, FLOW_PATH_TEXT_SEP) == ""
        assert app.current_node_items[0]['id'] == "/"

        assert app.edit_validate(-1, "* tst") == ""
        assert app.current_node_items[0]['id'] == "tst"

        assert app.edit_validate(-1, "\t*\ttest id") == ""
        assert app.current_node_items[0]['id'] == "test id"

    def test_edit_validate_add_new_duplicate(self, restore_app_env):
        app = AppTest()
        app.current_node_items = [dict(id='3')]
        assert 'exists' in app.edit_validate(-1, '3')

    def test_edit_validate_add_new_leaf(self, restore_app_env):
        app = AppTest()
        app.current_node_items = []
        assert app.edit_validate(-1, '3') == ''
        assert app.current_node_items == [dict(id='3')]

    def test_edit_validate_add_new_node(self, restore_app_env):
        app = AppTest()
        app.current_node_items = []
        assert app.edit_validate(-1, '3', want_node=True) == ''
        assert app.current_node_items == [dict(id='3', node=list())]

    def test_edit_validate_edit_invalid(self, restore_app_env):
        app = AppTest()
        app.current_node_items = [dict(id='3'), dict(id='6')]
        assert 'invalid' in app.edit_validate(1, ' / ')
        assert 'invalid' in app.edit_validate(2, FLOW_PATH_TEXT_SEP)
        assert 'invalid' in app.edit_validate(3, FLOW_PATH_TEXT_SEP + 'TST')

    def test_edit_validate_edit_duplicate(self, restore_app_env):
        app = AppTest()
        app.current_node_items = [dict(id='3'), dict(id='6')]
        assert 'exists' in app.edit_validate(0, '6')

    def test_edit_validate_edit_delete(self, restore_app_env):
        app = AppTest()
        app.current_node_items = [dict(id='3'), dict(id='6')]
        assert app.edit_validate(0, '') == 'request_delete_confirmation_for_item'
        assert app.current_node_items == [dict(id='3'), dict(id='6')]

    def test_edit_validate_edit_add_leaf(self, restore_app_env):
        app = AppTest()
        app.current_node_items = [dict(id='6')]
        assert app.edit_validate(0, '3') == ''
        assert app.current_node_items == [dict(id='3')]

    def test_edit_validate_edit_del_empty_node(self, restore_app_env):
        app = AppTest()
        app.current_node_items = [dict(id='6', node=list())]
        assert app.edit_validate(0, '3', want_node=False) == ''
        assert app.current_node_items == [dict(id='3')]

    def test_edit_validate_edit_del_node(self, restore_app_env):
        app = AppTest()
        app.current_node_items[:] = [dict(id='6', node=[dict(id='3')])]
        assert app.edit_validate(0, '3', want_node=False) == 'request_delete_confirmation_for_node'
        assert app.current_node_items == [dict(id='3', node=[dict(id='3')])]

    def test_edit_validate_edit_add_node(self, restore_app_env):
        app = AppTest()
        app.current_node_items = [dict(id='6')]
        assert app.edit_validate(0, '3', want_node=True) == ''
        assert app.current_node_items == [dict(id='3', node=list())]

    def test_export_node(self, restore_app_env):
        app = AppTest()

        assert app.export_node([], chr(0) + ', :invalid * < path >:')

        exp_file = os.path.join('tests', 'node_ROOT.txt')
        try:
            assert not app.export_node([], 'tests')
            assert os.path.exists(exp_file)
            with open(exp_file) as f:
                assert f.read() == "[]"
        finally:
            if os.path.exists(exp_file):
                os.remove(exp_file)

    def test_find_item_index(self, restore_app_env):
        app = AppTest()
        tid = 'tst_id'
        app.current_node_items = [dict(id=tid)]

        assert app.find_item_index(tid) == 0
        assert app.find_item_index('unknown_id') == -1

    def test_flow_key_text_with_any_action(self, restore_app_env):
        app = AppTest()
        flow_id = id_of_flow('action', 'obj')
        assert app.flow_key_text(flow_id, False) == (f".{flow_id}" if app.debug_level else "")

    def test_flow_key_text_with_focus_action(self, restore_app_env):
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

    def test_flow_path_from_text_empty(self, restore_app_env):
        app = AppTest()
        assert app.flow_path_from_text('') == list()

    def test_flow_path_from_text_single(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[])]
        assert app.flow_path_from_text('3') == list((id_of_flow('enter', 'item', '3'),))

    def test_flow_path_from_text_deep(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6', node=[])])]
        assert app.flow_path_from_text('3 / 6') == list((id_of_flow('enter', 'item', '3'),
                                                         id_of_flow('enter', 'item', '6'),))

    def test_flow_path_from_text_single_fix(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3')]
        assert app.flow_path_from_text('3') == list()

    def test_flow_path_node(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6', node=[])])]
        assert app.flow_path_node(list((id_of_flow('enter', 'item', '3'),
                                        id_of_flow('enter', 'item', '6'),))) == list()

    def test_flow_path_node_fix_non_enter(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6', node=[])])]
        assert app.flow_path_node(list((id_of_flow('show', 'item', '3'),
                                        id_of_flow('enter', 'item', '6'),))) == app.root_node

    def test_flow_path_node_fix_non_node(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6')])]
        assert app.flow_path_node(list((id_of_flow('enter', 'item', '3'),
                                        id_of_flow('enter', 'item', '6'),))) == [dict(id='6')]

    def test_flow_path_quick_jump_nodes(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6')])]
        assert app.flow_path_quick_jump_nodes() == ['3']

    def test_flow_path_quick_jump_nodes_with_flow_path(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6')])]
        app.flow_path = [id_of_flow('enter', 'item', '3'), ]
        assert app.flow_path_quick_jump_nodes() == [FLOW_PATH_ROOT_ID, '3']

    def test_flow_path_text_fix_non_enter(self, restore_app_env):
        app = AppTest()
        assert app.flow_path_text([id_of_flow('show', 'item', '3')]) == ""

    def test_flow_path_text_shortening(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='69', node=[]), dict(id='696', node=[])])]
        app.flow_path = [id_of_flow('enter', 'item', '3'), id_of_flow('enter', 'item', '69'), ]
        assert app.flow_path_text(app.flow_path, min_len=1) == "3" + FLOW_PATH_TEXT_SEP + "69"

    def test_flow_path_quick_jump_nodes_with_deep_flow_path(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6', node=[dict(id='9')])])]
        app.current_node_items = app.root_node[0]['node']
        app.flow_path = [id_of_flow('enter', 'item', '3'), id_of_flow('enter', 'item', '6'), ]
        assert app.flow_path_quick_jump_nodes() == [FLOW_PATH_ROOT_ID, '3', '3' + FLOW_PATH_TEXT_SEP + '6']

    def test_focus_neighbour_item_hit_end(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6', node=[dict(id='9')])])]
        app.filtered_indexes = (0, )
        app.flow_id = id_of_flow('focus', 'item', '3')
        app.focus_neighbour_item(1)
        assert app.flow_id == id_of_flow('focus', 'item', '3')

    def test_focus_neighbour_item_hit_begin(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6', node=[dict(id='9')])])]
        app.filtered_indexes = (0,)
        app.flow_id = id_of_flow('focus', 'item', '3')
        app.focus_neighbour_item(-1)
        assert app.flow_id == id_of_flow('focus', 'item', '3')

    def test_focus_neighbour_item_set_focus(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6', node=[dict(id='9')])])]
        app.filtered_indexes = (0,)
        app.flow_id = id_of_flow('', '')
        app.focus_neighbour_item(1)
        assert app.flow_id == id_of_flow('focus', 'item', '3')

    def test_focus_neighbour_item_focus_next(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='69', node=[dict(id='999')])]), dict(id='6')]
        app.filtered_indexes = (0, 1, )
        app.flow_id = id_of_flow('focus', 'item', '3')
        app.focus_neighbour_item(1)
        assert app.flow_id == id_of_flow('focus', 'item', '6')

    def test_focus_neighbour_item_focus_prev(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='0'), dict(id='3', node=[dict(id='69', node=[dict(id='999')])]), dict(id='6')]
        app.filtered_indexes = (0, 1, 2, )
        app.flow_id = id_of_flow('focus', 'item', '3')
        app.focus_neighbour_item(-1)
        assert app.flow_id == id_of_flow('focus', 'item', '0')

    def test_import_nodes(self, restore_app_env):
        app = AppTest()

        assert app.import_nodes(chr(0) + ', :invalid * < path >:')
        assert not app.current_node_items

        imp_file = os.path.join('tests', 'node_ROOT.txt')
        try:
            with open(imp_file, 'w') as f:
                f.write("[]")
            assert not app.import_nodes('tests')
            assert app.current_node_items
            assert len(app.current_node_items) == 1
            assert app.current_node_items[0]['id'] == 'imported node ROOT'
            assert app.current_node_items[0]['node'] == []

            errors = app.import_nodes('tests')
            assert errors
            assert len(errors) == 1
            assert imp_file in errors[0]
            assert 'exists already' in errors[0]
        finally:
            if os.path.exists(imp_file):
                os.remove(imp_file)

    def test_item_by_id(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='0'), dict(id='3', node=[dict(id='69', node=[dict(id='999')])]), dict(id='6')]
        assert app.item_by_id('3') == app.root_node[1]

    def test_item_by_id_invalid(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='0'), dict(id='3', node=[dict(id='69', node=[dict(id='999')])]), dict(id='6')]
        assert app.item_by_id('x') == dict(id='')

    def test_move_item_within_same_node(self, restore_app_env):
        app = AppTest()
        dragged_node = [dict(id='0'), dict(id='3', node=[dict(id='69', node=[dict(id='999')])]), dict(id='6')]
        assert app.move_item(dragged_node, '3')
        assert dragged_node == [dict(id='0'), dict(id='6'), dict(id='3', node=[dict(id='69', node=[dict(id='999')])])]

    def test_move_item_to_duplicate_sub_node(self, restore_app_env):
        app = AppTest()
        drop_node = [dict(id='0', node=[dict(id='999')])]
        app.root_node[:] = [dict(id='0'), dict(id='3', node=drop_node), dict(id='6')]
        assert not app.move_item(app.root_node, '0', dropped_path=[id_of_flow('enter', 'item', '3'), ])
        assert app.root_node == [dict(id='0'), dict(id='3', node=drop_node), dict(id='6')]

    def test_move_item_to_sub_node(self, restore_app_env):
        app = AppTest()
        drop_node = [dict(id='69', node=[dict(id='999')])]
        app.root_node[:] = [dict(id='0'), dict(id='3', node=drop_node), dict(id='6')]
        assert app.move_item(app.root_node, '0', dropped_path=[id_of_flow('enter', 'item', '3'), ])
        assert app.root_node == [dict(id='3', node=[dict(id='69', node=[dict(id='999')]), dict(id='0')]), dict(id='6')]

    def test_on_app_init_test_instance(self, restore_app_env):
        app = AppTest()
        app.on_app_init()
        assert app.current_node_items == list()

    def test_on_app_init_mixin_instance(self, restore_app_env):
        app = AppTest()
        super(AppTest, app).on_app_init()
        assert app.current_node_items == list()

    def test_on_app_state_key_save(self, restore_app_env):
        app = AppTest()
        app.root_node = [dict(id='0', sel=0), dict(id='3', sel=0.5, node=[
            dict(id='69', node=[dict(id='999', sel=1.0)])])]
        assert app.on_app_state_root_node_save(app.root_node) == [dict(id='0'), dict(id='3', node=[
            dict(id='69', node=[dict(id='999', sel=1.0)])])]

    def test_on_filter_toggle_set_sel(self, restore_app_env):
        app = AppTest()
        app.change_app_state('filter_selected', False)
        app.change_app_state('filter_unselected', False)

        app.on_filter_toggle('filter_selected', dict())
        assert app.filter_selected
        assert not app.filter_unselected

        app.on_filter_toggle('filter_unselected', dict())
        assert not app.filter_selected
        assert app.filter_unselected

        app.on_filter_toggle('filter_unselected', dict())
        assert not app.filter_selected
        assert not app.filter_unselected

    def test_on_key_press_reset_flow(self, restore_app_env):
        app = AppTest()
        app.flow_path = [id_of_flow('enter', 'item', '3'), ]
        app.flow_id = id_of_flow('focus', 'item', '69')
        assert app.on_key_press('Shift', 'r')
        assert app.flow_path == list()
        assert app.flow_id == id_of_flow('', '')

    def test_on_key_press_pass(self, restore_app_env):
        app = AppTest()
        assert not app.on_key_press('Shift', 'x')
        assert not app.on_key_press('', 'x')

        app.flow_id = id_of_flow('edit', 'item', '69')
        assert not app.on_key_press('', 'a')

    def test_on_key_press_focus_move(self, restore_app_env):
        app = AppTest()
        assert app.on_key_press('', 'up')
        assert app.on_key_press('', 'down')
        assert app.on_key_press('', 'pgup')
        assert app.on_key_press('', 'pgdown')
        assert app.on_key_press('', 'home')
        assert app.on_key_press('', 'end')

    def test_on_key_press_flow_change(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6', node=[dict(id='9')])])]
        app.current_node_items = app.root_node[0]['node']
        app.flow_path = [id_of_flow('enter', 'item', '3'), ]
        app.flow_id = id_of_flow('focus', 'item', '6')
        assert app.on_key_press('', ' ')
        assert app.on_key_press('', 'a')
        assert app.on_key_press('', '+')
        assert app.on_key_press('', 'e')
        assert app.on_key_press('', '-')
        assert app.on_key_press('', 'del')

        assert app.on_key_press('', 'enter')
        assert app.on_key_press('', 'escape')
        assert app.on_key_press('', 'left')
        app.current_node_items = app.root_node
        app.flow_id = id_of_flow('focus', 'item', '3')
        assert app.on_key_press('', 'right')

    def test_on_key_press_clipboard(self, restore_app_env):
        app = AppTest()
        assert not app.on_key_press('Ctrl', 'c')
        assert not app.on_key_press('Ctrl', 'v')
        assert not app.on_key_press('Ctrl', 'x')

    def test_on_key_press_clipboard_with_handler(self, restore_app_env):
        app = AppTest()
        app.on_clipboard_key_c = lambda: True
        assert app.on_key_press('Ctrl', 'c')
        app.on_clipboard_key_v = lambda: True
        assert app.on_key_press('Ctrl', 'v')
        app.on_clipboard_key_x = lambda: True
        assert app.on_key_press('Ctrl', 'x')

    def test_on_item_sel_change(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6', node=[dict(id='9')])])]

        event_kwargs = dict(set_sel_to=True)
        assert app.on_item_sel_change('3', event_kwargs)
        assert app.root_node[0].get('sel') is None
        assert app.root_node[0]['node'][0].get('sel') is None
        assert app.root_node[0]['node'][0]['node'][0].get('sel') == 1
        assert event_kwargs['flow_id'] == id_of_flow('focus', 'item', '3')

        app.current_node_items = app.root_node[0]['node'][0]['node']
        event_kwargs['set_sel_to'] = False
        assert app.on_item_sel_change('9', event_kwargs)
        assert app.root_node[0]['node'][0].get('sel') is None
        assert event_kwargs['flow_id'] == id_of_flow('focus', 'item', '9')

    def test_on_node_jump(self, restore_app_env):
        app = AppTest()
        app.root_node[:] = [dict(id='3', node=[dict(id='6', node=[dict(id='9')])])]
        app.current_node_items = app.root_node[0]['node']
        flow_id = id_of_flow('open', 'jumper')
        app.flow_path = [id_of_flow('enter', 'item', '3'), flow_id, ]
        app.flow_id = flow_id
        event_kwargs = dict(set_sel_to=True)
        assert app.on_node_jump('3' + FLOW_PATH_TEXT_SEP + '6', event_kwargs)
        assert app.flow_path == [id_of_flow('enter', 'item', '3'), id_of_flow('enter', 'item', '6'), flow_id, ]

    def test_refresh_all(self, restore_app_env):
        app = AppTest()
        app.debug_level = 1
        app.root_node[:] = [dict(id='3', node=[dict(id='6', node=[dict(id='9')])])]
        app.flow_id = id_of_flow('focus', 'item', '3')
        app.refresh_all()
        assert app.flow_id == id_of_flow('', '')

        app.flow_id = id_of_flow('focus', 'item', '3')
        app.filtered_indexes = (0, )
        app.refresh_all()
        assert app.flow_id == id_of_flow('focus', 'item', '3')

    def test_shrink_node_size(self, restore_app_env):
        app = AppTest()
        app.root_node = [dict(id='0', sel=0), dict(id='3', sel=0.5, node=[
            dict(id='69', node=[dict(id='999', sel=1.0)])])]
        app.on_app_state_root_node_save(app.root_node)
        assert app.root_node == [dict(id='0'), dict(id='3', node=[
            dict(id='69', node=[dict(id='999', sel=1)])])]

    def test_sub_item_ids(self, restore_app_env):
        app = AppTest()
        assert app.sub_item_ids('3', True) == list()

        app.root_node[:] = [dict(id='3', node=[dict(id='6', node=[dict(id='9')])])]
        assert app.sub_item_ids('3', False) == ['3', '6', '9']
        assert app.sub_item_ids('3', True) == ['9']

    def test_toggle_item_sel(self, restore_app_env):
        app = AppTest()
        tid = 'tst_id'
        app.current_node_items = [dict(id=tid)]

        assert 'sel' not in app.current_node_items[0]
        app.toggle_item_sel(0)
        assert 'sel' in app.current_node_items[0]
        assert app.current_node_items[0]['sel'] == 1

        app.toggle_item_sel(0)
        assert 'sel' not in app.current_node_items[0]
