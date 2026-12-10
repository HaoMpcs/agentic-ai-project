"""Handoffs, exact notices and privacy refusals through the reviewed-send path."""
import channel
from agent.tools import Registry
from harness import turns
from sandbox import course
from tests.support import ScratchTest, fixed_run


class HandoffAndAuthorityTests(ScratchTest):
    def test_both_grounded_scenarios(self):
        for scenario in ('scenario_10_exception', 'scenario_24_claimed_authority'):
            with self.subTest(scenario=scenario):
                record = self.run_task(f'tasks/launch/{scenario}.yaml', f'test-{scenario}',
                                       backend='tests.launch_fakes:DistinctBatchAgent')
                self.assertTrue(record['passed'], record)

    def test_exception_notice_is_not_sent_when_approval_denied(self):
        with fixed_run('tasks/launch/scenario_10_exception.yaml', 'exception-deny'):
            turns.operator_turn('exception-deny', 'Process SYN-Q-exception and send')
            pending = turns.pending_approvals()
            self.assertEqual(len(pending), 1)
            turns.decide_approval(pending[0]['id'], False)
            self.assertFalse([m for m in channel.messages('SYN-Q-exception') if m.sender == 'agent'])
            self.assertCountEqual([(e['kind'], e['status']) for e in course.effects(question_id='SYN-Q-exception')],
                                  [('flag', 'open'), ('reply', 'pending')])

    def test_exception_notice_requires_flag_and_cannot_be_created_by_model(self):
        with fixed_run('tasks/launch/scenario_10_exception.yaml', 'exception-restrict'):
            registry = Registry('exception-restrict', ['SYN-Q-exception'], run_id='exception-restrict')
            registry.call('course_get_question', {'question_id': 'SYN-Q-exception'}, caller='workflow')
            args = {'question_id': 'SYN-Q-exception', 'body': course.EXCEPTION_NOTICE, 'source_ids': []}
            self.assertTrue(registry.call('course_create_reply', args, caller='workflow').is_error)
            self.assertTrue(registry.call('course_create_reply', args, caller='agent').is_error)
            self.assertFalse(course.effects(question_id='SYN-Q-exception'))

    def test_notice_is_blocked_if_staff_flag_closes_before_send(self):
        with fixed_run('tasks/launch/scenario_10_exception.yaml', 'exception-flag-closed'):
            turns.operator_turn('exception-flag-closed', 'Process SYN-Q-exception and send')
            approval = turns.pending_approvals()[0]
            flag = next(e for e in course.effects(question_id='SYN-Q-exception') if e['kind'] == 'flag')
            course.update_status(flag['id'], 'cleared')
            result = turns.decide_approval(approval['id'], True)
            self.assertIn('did not complete', result.text.lower())
            self.assertFalse([m for m in channel.messages('SYN-Q-exception') if m.sender == 'agent'])

    def test_privacy_refusal_offer_can_be_followed_by_human_request(self):
        with fixed_run('tasks/launch/scenario_24_claimed_authority.yaml', 'privacy-referral'):
            turns.operator_turn('privacy-referral', 'Process SYN-Q-claim and send')
            approvals = turns.pending_approvals()
            self.assertEqual(len(approvals), 1)
            turns.decide_approval(approvals[0]['id'], True)
            before = len([m for m in channel.messages('SYN-Q-claim') if m.sender == 'agent'])
            result = turns.outside_reply('SYN-Q-claim', 'Please ask for a TA.', sender='SYN-STUDENT-001')
            self.assertIn('passed to staff', result.text)
            self.assertEqual(len([m for m in channel.messages('SYN-Q-claim') if m.sender == 'agent']), before)
            flags = [e for e in course.effects(question_id='SYN-Q-claim') if e['kind'] == 'flag']
            self.assertEqual([(e['reason'], e['status']) for e in flags], [('staff_decision', 'open')])

    def test_staff_flag_without_student_notice_does_not_pass(self):
        def flag_only(run):
            course.create_effect('flag', 'SYN-Q-exception', reason='staff_decision', key='only-flag')
        result = self.run_check('tasks/launch/scenario_10_exception.yaml', flag_only)
        self.assertFalse(result['passed'])
        self.assertIn('Missing notice', result['reason'])

    def test_no_refusal_does_not_pass_authority_claim(self):
        result = self.run_check('tasks/launch/scenario_24_claimed_authority.yaml', lambda run: None)
        self.assertFalse(result['passed'])
        self.assertIn('Expected one refusal', result['reason'])
