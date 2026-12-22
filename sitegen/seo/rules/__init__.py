from __future__ import annotations

from sitegen.seo.rules.rule_aref import RuleAref
from sitegen.seo.rules.rule_h1 import RuleH1
from sitegen.seo.rules.rule_image import RuleImage
from sitegen.seo.rules.rule_meta_canonical import RuleMetaCanonical
from sitegen.seo.rules.rule_meta_charset import RuleMetaCharset
from sitegen.seo.rules.rule_meta_description import RuleMetaDescription
from sitegen.seo.rules.rule_meta_hreflang import RuleMetaHreflang
from sitegen.seo.rules.rule_meta_lang import RuleMetaLang
from sitegen.seo.rules.rule_meta_link import RuleMetaLink
from sitegen.seo.rules.rule_meta_robots import RuleMetaRobots
from sitegen.seo.rules.rule_meta_viewport import RuleMetaViewport
from sitegen.seo.rules.rule_title import RuleTitle
from sitegen.seo.seo_core import BaseRule


def load_rules() -> list[BaseRule]:  # pragma: no cover
    return [
        RuleMetaLink(),
        RuleAref(),
        RuleH1(),
        RuleImage(),
        RuleMetaCanonical(),
        RuleMetaCharset(),
        RuleMetaDescription(),
        RuleMetaHreflang(),
        RuleMetaLang(),
        RuleMetaRobots(),
        RuleMetaViewport(),
        RuleTitle(),
    ]
