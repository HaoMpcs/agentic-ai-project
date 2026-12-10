"""Keep the observed single-job failure visible until both jobs are implemented."""
from tests.support import ScratchTest


class Launch06Tests(ScratchTest):
    def test_scripted_two_job_backend_produces_both_effects(self):
        record = self.run_task('tasks/launch/scenario_06_two_jobs.yaml', 'launch06-two-jobs',
                               backend='tests.launch_fakes:TwoJobAgent')
        self.assertTrue(record['passed'], record)

    def test_one_effect_does_not_pass_a_two_job_case(self):
        from sandbox import course

        def plant_one_job(run):
            course.create_effect('flag', 'SYN-Q-two-jobs', reason='private_request', key='only-one-job')

        result = self.run_check('tasks/launch/scenario_06_two_jobs.yaml', plant_one_job)
        self.assertFalse(result['passed'])
        self.assertIn('single staff flag and a single reply', result['reason'])
