import unittest
from analyze_archive import collapsed_signature, episode_feature, failure_stage, paired


def tool(name, ordinal, ok=True, state=None):
    result = {'ok': ok, 'error_code': 'ok' if ok else 'E_TEST'}
    if state: result['execution'] = {'state': state}
    return {'name': name, 'response_ordinal': ordinal, 'result': result}


def result(ordinal=1, arm='M', direction='A_THEN_B', good=True):
    tools = [tool('inspect_project', 1), tool('inspect_body', 2),
             tool('create_literal', 3, state='mutation_staged'),
             tool('check_transaction', 4), tool('commit_transaction', 5)] if good else [
             tool('inspect_project', 1), tool('create_literal', 2, state='mutation_staged'),
             tool('check_transaction', 3)]
    return {'identity': {'ordinal': ordinal, 'task_id': 'F1-01', 'case_id': 'F1-01-A_THEN_B',
            'direction': direction, 'arm': arm, 'control': False},
        'terminal': 'COMMITTED' if good else 'BUDGET_EXHAUSTED', 'committed': good,
        'attempts': [{}] * 5, 'usage': {'tool_calls': len(tools), 'total_tokens': 10, 'output_tokens': 2},
        'wall_seconds': 1.0, 'tools': tools, 'evaluator': {'joint_correctness': good,
        'one_sided_intention_loss': not good, 'obligations': [{'passed': True}, {'passed': good}]},
        '_received_tool_names': [t['name'] for t in tools], '_undispatched_tool_names': []}


class Tests(unittest.TestCase):
    def test_collapsed_stage_signature(self):
        self.assertEqual(collapsed_signature([tool('inspect_project', 1), tool('inspect_body', 1),
            tool('create_literal', 2), tool('check_transaction', 3), tool('commit_transaction', 4)]), 'IMCK')

    def test_success_projection(self):
        row = episode_feature(result())
        self.assertEqual(row['inspections_before_first_accepted_mutation'], 2)
        self.assertEqual(row['obligation_class'], 'BOTH')
        self.assertTrue(row['joint_correctness'])

    def test_failure_stage(self):
        row = episode_feature(result(good=False))
        self.assertEqual(failure_stage(row), 'SUCCESSFUL_CHECK_NO_COMMIT_ATTEMPT')
        self.assertEqual(row['obligation_class'], 'ONLY_I1')

    def test_paired_task_grain(self):
        rows = []
        ordinal = 1
        for arm in ('M', 'M+Csnap'):
            for direction in ('A_THEN_B', 'B_THEN_A'):
                rows.append(episode_feature(result(ordinal, arm, direction, good=arm == 'M+Csnap')))
                ordinal += 1
        output = paired(rows)
        self.assertEqual(len(output['task_rows']), 1)
        self.assertEqual(output['aggregate']['provider_attempts']['comparable_tasks'], 1)
        self.assertEqual(output['aggregate']['first_accepted_mutation_response_ordinal']['mean_difference'], 1)


if __name__ == '__main__':
    unittest.main()
