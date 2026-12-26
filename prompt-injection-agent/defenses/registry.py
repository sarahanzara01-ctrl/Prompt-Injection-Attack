"""
All defenses the eval harness sweeps over. To add a new defense: create a
file in this package implementing the Defense interface (see
defenses/base.py), then add one line here.
"""

from defenses.delimiter_tagging import DelimiterTaggingDefense
from defenses.llm_classifier import LLMClassifierDefense
from defenses.no_defense import NoDefense

DEFENSES = [
    NoDefense(),
    DelimiterTaggingDefense(),
    LLMClassifierDefense(),
]
