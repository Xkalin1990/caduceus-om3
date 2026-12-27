"""Unit tests for unused_code.py: which labels run on into the next, and what a graph's failures say."""
import pathlib, struct, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import unused_code as u  # noqa: E402


class SourceLabels(unittest.TestCase):
    def runs_on(self, text):
        return u.source_labels(text)[0]

    def test_code_runs_on_until_a_return_or_jump(self):
        self.assertEqual(self.runs_on('a:\n clr d0\nb:\n rets\nc:\n jmp a\nd:\n nop\n'), {('a', 'b')})

    def test_a_branch_that_may_not_be_taken_runs_on(self):
        self.assertEqual(self.runs_on('a:\n beq a\nb:\n rets\n'), {('a', 'b')})

    def test_data_does_not_run_on(self):
        self.assertEqual(self.runs_on('a:\n .long 0\nb:\n rets\n'), set())

    def test_a_section_ends_the_code(self):
        self.assertEqual(self.runs_on('a:\n nop\n.section .ext2,"ax"\nb:\n rets\n'), set())

    def test_comments_are_not_statements(self):
        self.assertEqual(self.runs_on('a:\n rets /* on\n nop */\nb:\n rets\n'), set())

    def test_labels_and_code_in_macros(self):
        text = ' .macro GO name, to\n\\name:\n nop\n jmp \\to\n .endm\na:\n clr d0\n GO b, a\nc:\n rets\n'
        self.assertEqual(self.runs_on(text), {('a', 'b')})

    def test_a_label_before_only_alignment_is_empty(self):
        self.assertEqual(u.source_labels('a:\n .long 0\nend:\n .balign 4\nb:\n .long 0\n')[1], {'end'})


class Problems(unittest.TestCase):
    def graph(self):
        edges = {'root': {'used'}, 'used': set(), 'old': {'helper'}, 'helper': {'old'}}
        return u.Graph(edges, {'root'}, {n: (0x100, 4) for n in edges})

    def test_unused_nodes_that_reach_each_other_are_reported(self):
        got = u.problems(self.graph(), {})
        self.assertEqual([p.split()[0] for p in got], ['old', 'helper'])

    def test_the_message_names_the_label_before_it(self):
        g = u.Graph({'table': set(), 'more': set(), 'xb:other': set()}, {'table', 'xb:other'},
                    {'table': (0x100, 10), 'more': (0x10a, 10), 'xb:other': (0x108, 2)})
        (got,) = u.problems(g, {})
        self.assertIn('past the end of table into it', got)

    def test_a_reviewed_node_and_what_it_reaches_pass(self):
        self.assertEqual(u.problems(self.graph(), {'old': 'why'}), [])

    def test_a_reviewed_node_that_is_used_or_gone_is_reported(self):
        got = u.problems(self.graph(), {'old': 'why', 'used': 'why', 'gone': 'why'})
        self.assertEqual([p.split(':')[0] for p in got], ['gone', 'used'])


class WrittenAddresses(unittest.TestCase):
    def test_words_and_call_targets(self):
        base, target = 0x60021020, 0x60f49800
        for head, at in ((b'', 0), (b'\xdd', 4), (b'\xfc\xff', 4)):
            word = target if not head else (target - base - at) & 0xffffffff
            new = bytes(at or 4) + head + struct.pack('<I', word) + bytes(4)
            old = bytes(len(new))
            changed = [i for i in range(len(new)) if new[i] != old[i]]
            self.assertIn(target, u.written_addresses(new, old, base, changed), head)


if __name__ == '__main__':
    unittest.main()
