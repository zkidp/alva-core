"""Public-only protocol boundary checks; no compiler, tasks or model needed."""
import unittest
from wp5_constructor import Navigator, clues, complete_function, regex_word
from run_h5_synthetic import covered, source_function


class ConstructorTests(unittest.TestCase):
    def test_clue_priority_and_exact_byte_dedup(self):
        self.assertEqual(clues('正文 a.b.fn 和 "literal" a.b.fn xxxxxxxxx word'),
                         ['a.b.fn','literal','xxxxxxxxx','word'])
        self.assertEqual(len(clues(' '.join('token'+str(i) for i in range(20)))),8)

    def test_decl_braces_in_strings(self):
        text='fn foo(x: string) -> string pure { concat("}", x) }\nfn bar() -> i64 pure { 1 }'
        self.assertTrue(complete_function(text,'foo'))
        self.assertEqual(source_function(text,'foo'),text.split('\n')[0])
        self.assertFalse(complete_function('fn foo() -> string pure { "}"','foo'))

    def test_native_and_outer_share_four_page_limit(self):
        calls=[]
        def call(name,args):
            calls.append((name,args))
            if name=='search_functions':
                return 'code r1 search_functions offset=0 next=20\n{"matches":[],'
            return 'code r1 search_functions offset=20\n"next_offset":'+str(args['offset']+1)+'}'
        nav=Navigator(call,'N')
        nav.pages('search_functions',{'query':'foo'},native=True)
        self.assertEqual(len(calls),4)
        self.assertTrue(nav.truncations)

    def test_candidate_cap_and_order(self):
        nav=Navigator(lambda name,args:'code r1 entity offset=0\nfn f() -> i64 pure { 1 }','N')
        budget=[]
        nav.read_candidates([('function','m.f'+str(i),None) for i in range(14)],budget)
        self.assertEqual(len(nav.entities),12)
        self.assertEqual(nav.entities[0],'m.f0')
        self.assertEqual(nav.entities[-1],'m.f11')
        self.assertTrue(nav.cap_hits)

    def test_evidence_does_not_bridge_unread_gap(self):
        nav={'entities':[],'reads':[{'path':'a','start':1,'code':'abc\n'},
                                  {'path':'a','start':3,'code':'def\n'}]}
        self.assertFalse(covered(nav,'m.f','abc\ndef'))
        nav['reads'][1]['start']=2
        self.assertTrue(covered(nav,'m.f','abc\ndef'))


if __name__=='__main__':unittest.main()
