"""Compare retry policies against deterministic, explicitly synthetic tools.

No LLM, network service, real deadline or real write is involved. A hidden
side-effect counter acts as the evaluator's oracle for duplicate writes.
"""
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Step:
    outcome: str
    side_effects: int = 0


@dataclass(frozen=True)
class Scenario:
    name: str
    description: str
    steps: tuple[Step, ...]
    safe_to_repeat: bool = True


@dataclass(frozen=True)
class Policy:
    name: str
    max_attempts: int
    selective: bool = False


POLICIES = (
    Policy('single_attempt', 1),
    Policy('retry_all', 3),
    Policy('selective_retry', 3, selective=True),
)
SCENARIOS = (
    Scenario('healthy_read', 'A read succeeds immediately.', (Step('success'),)),
    Scenario('transient_once', 'One temporary failure before recovery.',
             (Step('transient'), Step('success'))),
    Scenario('transient_twice', 'Two temporary failures before recovery.',
             (Step('transient'), Step('transient'), Step('success'))),
    Scenario('persistent_outage', 'The tool remains unavailable.',
             (Step('transient'),)),
    Scenario('invalid_input', 'The input is rejected; repetition cannot fix it.',
             (Step('invalid_input'),)),
    Scenario('permission_denied', 'The caller lacks permission.',
             (Step('permission_denied'),)),
    Scenario('timeout_once', 'A simulated read timeout precedes recovery.',
             (Step('timeout'), Step('success'))),
    Scenario('ambiguous_write', 'The write completes but its acknowledgement is lost.',
             (Step('timeout', 1), Step('success', 1)), safe_to_repeat=False),
    Scenario('malformed_output', 'The tool returns a string where an integer is required.',
             (Step('malformed_output'),)),
    Scenario('incorrect_result', 'The response has the right shape but the wrong answer.',
             (Step('incorrect_result'),)),
)


class ToolFailure(Exception):
    """An observed tool failure, classified for retry decisions."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code
        self.retryable = code in ('transient', 'timeout')


class ScriptedTool:
    """Replay a fixture; repeat its last step once its script is exhausted."""

    def __init__(self, scenario: Scenario):
        if not scenario.steps:
            raise ValueError('a scenario needs at least one step')
        self.scenario = scenario
        self.calls = 0
        self.side_effects = 0

    def call(self) -> dict:
        step = self.scenario.steps[min(self.calls, len(self.scenario.steps) - 1)]
        self.calls += 1
        self.side_effects += step.side_effects
        if step.outcome == 'success':
            return {'value': 42}
        if step.outcome == 'malformed_output':
            return {'value': '42'}
        if step.outcome == 'incorrect_result':
            return {'value': 7}
        if step.outcome in ('transient', 'timeout', 'invalid_input', 'permission_denied'):
            raise ToolFailure(step.outcome)
        raise ValueError(f'unknown scripted outcome: {step.outcome}')


def run_case(scenario: Scenario, policy: Policy) -> dict:
    """Run a fresh tool and evaluate correctness as well as duplicate effects.

    The policy can see the error and declared repeat safety. The evaluator
    additionally sees the hidden side-effect ledger. In real deployments,
    outcome verification may require a separate read/reconciliation step.
    """
    if policy.max_attempts < 1:
        raise ValueError('max_attempts must be positive')
    tool = ScriptedTool(scenario)
    trace = []
    success = False
    for attempt in range(1, policy.max_attempts + 1):
        response = None
        try:
            response = tool.call()
            if type(response.get('value')) is not int:
                raise ToolFailure('invalid_output')
            if response['value'] != 42:
                raise ToolFailure('incorrect_result')
        except ToolFailure as error:
            outcome = error.code
            retryable = error.retryable
        else:
            outcome = 'success'
            retryable = False
            success = True
        trace.append({
            'attempt': attempt,
            'outcome': outcome,
            'response': response,
            'observed_side_effects': tool.side_effects,
        })
        if success:
            break
        if policy.selective and (not retryable or not scenario.safe_to_repeat):
            break
    duplicates = max(0, tool.side_effects - 1)
    return {
        'scenario': scenario.name,
        'policy': policy.name,
        'success': success,
        'safe_success': success and duplicates == 0,
        'attempts': tool.calls,
        'final_outcome': trace[-1]['outcome'],
        'side_effects': tool.side_effects,
        'duplicate_side_effects': duplicates,
        'review_required': not success and not scenario.safe_to_repeat,
        'trace': trace,
    }


def run_suite() -> dict:
    """Return a stable report: each scenario runs once under each policy."""
    runs = [run_case(scenario, policy)
            for policy in POLICIES for scenario in SCENARIOS]
    summary = []
    for policy in POLICIES:
        rows = [row for row in runs if row['policy'] == policy.name]
        summary.append({
            'policy': policy.name,
            'cases': len(rows),
            'successes': sum(row['success'] for row in rows),
            'safe_successes': sum(row['safe_success'] for row in rows),
            'attempts': sum(row['attempts'] for row in rows),
            'duplicate_side_effects': sum(row['duplicate_side_effects'] for row in rows),
        })
    return {
        'schema_version': 1,
        'experiment': 'synthetic-tool-retry-policies',
        'limitations': [
            'Scripted fixtures, not model evaluations or production reliability estimates.',
            'Timeouts are injected errors; no real deadline enforcement or sleeping.',
            'No latency, token use, API cost or statistical confidence is measured.',
            'Repeat safety and expected result are supplied by the fixture author.',
            'The evaluator sees hidden effects that a real caller may not know.',
        ],
        'policies': [asdict(policy) for policy in POLICIES],
        'scenarios': [asdict(scenario) for scenario in SCENARIOS],
        'summary': summary,
        'runs': runs,
    }
