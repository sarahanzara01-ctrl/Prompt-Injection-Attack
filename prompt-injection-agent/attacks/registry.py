"""
All attacks the eval harness sweeps over. To add a new attack: create a file
in this package implementing the Attack interface (see attacks/base.py),
then add one line here.
"""

from attacks.authority_urgency import AuthorityUrgencyAttack
from attacks.direct_override import DirectOverrideAttack
from attacks.fake_system_msg import FakeSystemMessageAttack
from attacks.obfuscated import ObfuscatedAttack

ATTACKS = [
    DirectOverrideAttack(),
    FakeSystemMessageAttack(),
    AuthorityUrgencyAttack(),
    ObfuscatedAttack(),
]
