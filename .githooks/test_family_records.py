import unittest, family_records as fr
SOUP = 'x'
REC = 'Feeling: a pack that hunts together\nOwner yes: yes go\nLab: trio harm 0.3, synergy 0.05\n'
def run(rec, files=('games/g/tools/lab/families/f.js', 'games/g/units/f.family.md')):
    return fr.problems(list(files), lambda f: SOUP if f.endswith('.js') else rec)
class T(unittest.TestCase):
    def test_good(self): self.assertEqual(run(REC), [])
    def test_no_record(self): self.assertTrue(run(REC, ('games/g/tools/lab/families/f.js',)))
    def test_no_synergy(self): self.assertTrue(run(REC.replace('synergy 0.05', 'synergy -0.05')))
    def test_no_owner_yes(self): self.assertTrue(run(REC.replace('Owner yes: yes go\n', '')))
    def test_soup_must_pass(self): self.assertTrue(fr.problems(['games/g/units/f-soup.md'], lambda f: 'not a soup'))
if __name__ == '__main__': unittest.main()
