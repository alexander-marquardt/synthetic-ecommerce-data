"""Line finishing and attribute assembly: sparsity, the measurement-system and
standards attributes, series uniqueness, the finished line and its price draw.

Split from :mod:`.generate` (elastic/prism-industrial-products#266): the
generator inherits :class:`FinishMixin` and these methods read its state
through ``self``.
"""

from __future__ import annotations

import hashlib
import random
from dataclasses import replace

from synthetic_ecommerce_data.core import brands, noise, price
from synthetic_ecommerce_data.core.model import (
    Attribute,
    ProductLine,
    Sku,
    keyword_attribute,
    multi_attribute,
    pricing_unit_for,
)
from synthetic_ecommerce_data.core.naming import (
    Title,
    build_title,
    states_value,
)
from synthetic_ecommerce_data.core.variant_axes import variant_axes
from synthetic_ecommerce_data.core.voice import product_name, voice_for
from synthetic_ecommerce_data.domains.industrial import (
    compat,
    conformance,
    hammers,
)
from synthetic_ecommerce_data.domains.industrial.drafts import (
    MAX_MISSES,
    ChildDraft,
    LineDraft,
    RetiredAttribute,
    _weighted,
)
from synthetic_ecommerce_data.domains.industrial.grouped import SPEC_BOUND
from synthetic_ecommerce_data.domains.industrial.part_numbers import mfr_part_number
from synthetic_ecommerce_data.domains.industrial.taxonomy import drawing_for, image_id_for
from synthetic_ecommerce_data.domains.industrial.type_labels import label_for
from synthetic_ecommerce_data.domains.industrial.vocab import (
    MEASUREMENT_SYSTEM_NAMES,
    MEASUREMENT_SYSTEM_PRESENCE,
    MEASUREMENT_SYSTEM_VALUES,
    STANDARDS_FAMILY,
    STANDARDS_NAME,
    STANDARDS_PRESENCE,
    VOCAB,
)

#: The share of a product's SKU titles (of a line with variant axes) that name one of their
#: axis values. A SKU title MAY carry the axis value and is not required to (#657): the rest
#: leave it to the axis field (``variant_axes`` / ``facets``) that a selector reads, the way a
#: distributor's listing is uneven. Held by ``tests/test_sku_title_axis_657.py`` inside a band
#: around this figure. A product NAME never carries one, whatever this is. The hammer kinds
#: are the exception: their incidental-word decoys (#320) outrank a real hit only while the real
#: hit's title is the longer, so a hammer SKU title keeps its axis value.
AXIS_IN_TITLE = 0.70


class FinishMixin:
    """Attribute assembly and line finishing, mixed into :class:`~.generate.Generator`."""

    def _leaves_the_axis_to_its_field(self, product_id: str, sku: str) -> bool:
        """Whether this SKU's title leaves its axis value to the axis field.

        A hash of the seed and the SKU, not a draw from ``self.rng``: the shared stream does
        not shift, so every later draw of the build is the draw it was.
        """
        digest = hashlib.sha256(f"{self.config.seed}:axis-in-title:{product_id}:{sku}".encode())
        return int(digest.hexdigest()[:8], 16) / 0x100000000 >= AXIS_IN_TITLE

    def _thin_axis_titles(
        self,
        product_id: str,
        titles: list[Title],
        line_attrs: list[Attribute],
        built: list[tuple[str, list[Attribute], float, int]],
    ) -> list[Title]:
        """Take the axis value out of the titles of the SKUs that are to leave it to the field.

        The line's variant axes are derived the way the emitter derives them
        (:func:`~synthetic_ecommerce_data.core.emit.line_variant_axes`): the facet keys whose
        values vary across the SKUs. A chosen SKU's title is rebuilt from the segments it
        already had, less any that names one of its axis values; a segment with no attribute
        (the end shape) stays, so nothing else in the title is re-rolled. A title that has no
        axis value to lose is left as it was, and so is a one-SKU line.
        """
        if len(built) < 2:
            return titles
        profiles = [
            {a.facet_key: tuple(sorted(set(a.values or (a.value,)))) for a in (*line_attrs, *attrs)}
            for _, attrs, _, _ in built
        ]
        axes = set(variant_axes(profiles))
        if not axes:
            return titles
        thinned = list(titles)
        for index, ((sku, attrs, _, _), title) in enumerate(zip(built, titles, strict=True)):
            if not self._leaves_the_axis_to_its_field(product_id, sku):
                continue
            mine = [a for a in (*line_attrs, *attrs) if a.facet_key in axes]
            names = {a.name for a in mine}
            values = [v for a in mine for v in (a.values or (a.value,))]
            kept = tuple(
                segment
                for segment in title.segments
                if segment.attribute not in names
                and not any(states_value(segment.text(), value) for value in values)
            )
            # A title names at least one attribute after its type (#937).
            if len(kept) == len(title.segments) or not kept:
                continue
            candidate = build_title(title.item, kept, cap=self.config.title_length_cap)
            # No two SKUs of a line share a title (README, "Two properties are asserted over the
            # whole catalog"): a SKU whose thinned title is a sibling's keeps its axis value.
            if any(
                candidate.text == other.text
                for other_index, other in enumerate(thinned)
                if other_index != index
            ):
                self._bump("title_axis_kept_for_uniqueness")
                continue
            thinned[index] = candidate
            self._bump("title_axis_left_to_field")
        return thinned

    # -- the shared post-pass --------------------------------------------

    def _apply_sparsity(self, type_key: str, attrs: list[Attribute], scope: str) -> list[Attribute]:
        """Drop optional attributes at their measured presence rate."""
        return self._sparsify(type_key, attrs, scope)[0]

    def _sparsify(
        self, type_key: str, attrs: list[Attribute], scope: str
    ) -> tuple[list[Attribute], list[Attribute]]:
        """The published attributes, and the retired ones whose draw kept them.

        A retired attribute (#497) takes the draw its published self took, so no
        later draw moves, and is never published; the second list holds those
        the draw would have kept, which the "already made" check still counts.
        """
        rates = {spec.name: spec for spec in VOCAB[type_key] if spec.scope == scope}
        kept: list[Attribute] = []
        ghosts: list[Attribute] = []
        for attribute in attrs:
            if isinstance(attribute, RetiredAttribute):
                if self.rng.random() <= self.config.scaled_presence(attribute.presence):
                    ghosts.append(attribute)
                continue
            spec = rates.get(attribute.name)
            if spec is None:
                kept.append(attribute)
                continue
            if self.rng.random() <= self.config.scaled_presence(spec.presence):
                kept.append(attribute)
        return kept, ghosts

    @staticmethod
    def _claimable(type_key: str, draft: LineDraft) -> tuple[str, ...]:
        """Every standard this line conforms to, whether or not its record says so."""
        return conformance.applicable(
            type_key,
            {a.name: a.value for a in draft.line_attrs},
            metric=bool(draft.children) and draft.children[0].system == "mm",
            provenance=draft.provenance,
            standard=draft.standard,
            sizes=tuple(c.primary.value for c in draft.children if c.primary is not None),
        )

    def _made(
        self, type_key: str, draft: LineDraft, child: ChildDraft, system: Attribute
    ) -> tuple[Attribute, ...]:
        """Every attribute this SKU was made with, before sparsity and defects (gen#1446).

        It takes no draw. ``Standards`` is what the builder states and every standard the line
        conforms to, of which the record publishes a sample. What #497 retired is left out:
        no record publishes it.
        """
        authored = [
            a for a in (*draft.line_attrs, *child.attrs) if not isinstance(a, RetiredAttribute)
        ]
        stated = [v for a in authored if a.name == STANDARDS_NAME for v in (a.values or (a.value,))]
        standards = tuple(dict.fromkeys((*stated, *sorted(self._claimable(type_key, draft)))))
        return (
            *(a for a in authored if a.name != STANDARDS_NAME),
            *([multi_attribute(STANDARDS_NAME, standards)] if standards else []),
            system,
        )

    def _standards_attribute(self, type_key: str, draft: LineDraft) -> Attribute | None:
        """The standards this LINE conforms to, from :mod:`.conformance`'s
        truth table -- never a draw from a pool of standards for other parts."""
        if self.rng.random() > STANDARDS_PRESENCE:
            return None
        pool = self._claimable(type_key, draft)
        if not pool:
            return None
        how_many = self.rng.choices((1, 2, 3), weights=(0.45, 0.35, 0.20), k=1)[0]
        values = tuple(sorted(self.rng.sample(list(pool), k=min(how_many, len(pool)))))
        self._bump("standards_present")
        if len(values) > 1:
            self._bump("standards_multivalued")
        self._bump("standards_values", len(values))
        return multi_attribute(STANDARDS_NAME, values)

    def _repeat_a_pair(self, product_id: str, line_attrs: list[Attribute]) -> list[Attribute]:
        """Publish one ``Standards`` value twice on a few parents (#1).

        ``Standards = [ISO, ISO]`` is a repeated (name, value) PAIR on one
        parent, the shape that makes a nested count over-report without
        ``reverse_nested``; ``[ISO, DIN]`` is a repeated name only and every
        bucket still agrees. The draw has its own stream, keyed by the product,
        so no other value in the catalog moves, and it is made after the titles
        and copy are composed, so none of them reads the repeat. Real catalogs
        carry it (:attr:`~.GeneratorConfig.defect_repeated_pair`).
        """
        index = next((i for i, a in enumerate(line_attrs) if a.name == STANDARDS_NAME), None)
        if index is None:
            return line_attrs
        draws = random.Random(f"{self.config.seed}:repeated-pair:{product_id}")
        if draws.random() >= self.config.scaled_defect(self.config.defect_repeated_pair):
            return line_attrs
        attribute = line_attrs[index]
        values = list(attribute.values or (attribute.value,))
        at = draws.randrange(len(values))
        values.insert(at, values[at])
        repeated = replace(attribute, value=values[0], values=tuple(values))
        self._bump("defect_repeated_pair")
        return [*line_attrs[:index], repeated, *line_attrs[index + 1 :]]

    def _measurement_system(
        self, system: str, name: str, *, count: bool = True
    ) -> Attribute | None:
        """The measurement-system attribute, under the spelling its LINE uses.

        The spelling is chosen once per product line, not once per record. A
        line is one supplier's feed, and a supplier is internally consistent
        about what it calls this field; the inconsistency is BETWEEN families,
        which is exactly the case a field map has to absorb. Drawing it per
        record instead put all three spellings inside every product type,
        which is both less realistic and useless as a test of scoping.
        """
        if self.rng.random() > MEASUREMENT_SYSTEM_PRESENCE:
            return None
        truthful = (
            "Metric" if system == "mm" else str(_weighted(self.rng, MEASUREMENT_SYSTEM_VALUES))
        )
        if truthful == "Metric" and system == "in":
            truthful = "Fractional Inch"
        # The draw that once chose a contradicting value still stands, so no other
        # value in the build moves: the value is the truthful one (#404).
        self.rng.random()
        if count:
            self._bump("measurement_system_present")
        return keyword_attribute(name, truthful)

    #: spec a SKU must not share with another of its brand and type.
    IDENTIFIER_ATTRIBUTES = frozenset({"List Number"})
    #: What makes a SKU different is SUBSTANCE, never metadata: the
    #: measurement-system attribute (three spellings of one fact about the
    #: record's units) and the standards claimed are not what a shopper tells
    #: two parts apart by. Left out of both uniqueness checks, with the
    #: identifiers (the review of the 100K catalog: washers differing only by
    #: "Dimension Type" vs "System of Measurement").
    METADATA_ATTRIBUTES = frozenset(
        {STANDARDS_NAME, *(name for name, _ in MEASUREMENT_SYSTEM_NAMES)}
    )
    NOT_SUBSTANCE = IDENTIFIER_ATTRIBUTES | METADATA_ATTRIBUTES

    @classmethod
    def _spec_key(cls, type_key: str, brand: str, attributes: list[Attribute]) -> tuple:
        """What makes two SKUs the same product: type, brand, every attribute.

        Identifiers (``List Number``) are left out, and so is everything that
        is not an attribute -- the SKU, the product id, the image, the price
        and the stock. Brand is IN: the same standard part from two makers is
        two products, as on any marketplace.
        """
        spec = tuple(
            sorted(
                (a.name, a.value if a.values is None else "|".join(a.values))
                for a in attributes
                if a.name not in cls.NOT_SUBSTANCE
            )
        )
        return (type_key, brand, spec)

    def _draft_key(self, type_key: str, draft: LineDraft, child: ChildDraft) -> tuple:
        """A SKU's spec as its builder states it: before the draws finishing adds, so a run
        line can be judged before it is finished (``Generator._run_keeps``)."""
        attributes = [
            a
            for a in (*draft.line_attrs, *child.attrs)
            if not (isinstance(a, RetiredAttribute) and not a.distinguishes)
        ]
        return self._spec_key(type_key, draft.brand, attributes)

    def _unique_series(self, draft: LineDraft, line_attrs: list[Attribute]) -> None:
        """Give the product a series no other product of its brand has in this type.

        The set walked here is the type's own (:mod:`.typespec`), so it never
        sees another type's series. Names stay unique across types only
        because each type's series shape is disjoint from every other's
        (``BR###``, ``FD###``, ``ISO4017-``, ...). Nothing here enforces that;
        ``test_no_two_products_share_a_product_name_catalog_wide`` catches a
        clash after the fact.

        A drawn series already taken walks its trailing number up, one step at
        a time, to the first free one -- deterministic, and never a re-draw.
        The walk touches the series and the IDENTIFIER attributes that publish
        it (``List Number``) and NOTHING else: a value that carries meaning --
        a bearing number, a size -- is never rewritten, even when it equals the
        series (the first version walked 11,784 bearing numbers to numbers that
        are not bearings; tests/test_catalog_brands_voice.py now holds every
        bearing to its table entry).
        """
        taken = self._used_series
        series = draft.series
        while (draft.brand, series) in taken:
            head = series.rstrip("0123456789")
            tail = series[len(head) :]
            series = f"{head}{int(tail) + 1}" if tail else f"{series}1"
        taken.add((draft.brand, series))
        if series != draft.series:
            self._bump("series_walked")
            old = draft.series
            draft.series = series

            def walked(attribute: Attribute) -> Attribute:
                if attribute.name in self.IDENTIFIER_ATTRIBUTES and attribute.value == old:
                    return Attribute(attribute.name, series)
                return attribute

            line_attrs[:] = [walked(a) for a in line_attrs]
            draft.line_attrs = [walked(a) for a in draft.line_attrs]

    def _always_published(self, type_key: str) -> frozenset[str]:
        """The attributes sparsity never drops for this type (presence 1.0).

        Kept on the Generator, not in a ``functools.cache`` on the method: that cache held every
        Generator it was asked about, and each one's spec sets, for the life of the process
        (#839: about 120 MB per small build, 2.1 GB for ``tests/test_type_seam.py``).
        """
        if type_key not in self._always_published_by_type:
            self._always_published_by_type[type_key] = frozenset(
                spec.name
                for spec in VOCAB[type_key]
                if self.config.scaled_presence(spec.presence) >= 1.0
            )
        return self._always_published_by_type[type_key]

    def _differs_only_by_a_drop(
        self,
        type_key: str,
        brand: str,
        published: list[Attribute],
        retired_always: frozenset[str] = frozenset(),
    ) -> bool:
        """Whether a published spec is a subset or superset of one already made.

        Two SKUs whose published attributes differ only in that one lacks an
        attribute the other carries are NOT different to a shopper, whatever
        the dropped value was (measured on the first 100K build: 3,212 such
        SKUs). Compared within the bucket of SKUs that agree on every
        always-published attribute -- the only place a subset can live -- so
        the check stays cheap at 100K. Records the spec when it is new.
        """
        spec = frozenset(
            (a.name, a.value if a.values is None else "|".join(a.values))
            for a in published
            if a.name not in self.NOT_SUBSTANCE
        )
        always = self._always_published(type_key) | retired_always
        bucket = (type_key, brand, tuple(sorted(x for x in spec if x[0] in always)))
        made = self._published_specs.setdefault(bucket, [])
        if any(spec <= other or other <= spec for other in made):
            return True
        made.append(spec)
        return False

    def _finish_line(self, type_key: str, draft: LineDraft, index: int) -> ProductLine | None:
        rng = self.rng
        line_attrs, line_ghosts = self._sparsify(type_key, draft.line_attrs, "line")
        # A spec-bound run line states its whole line. Each SKU of a line missing its Material
        # differs by a drop from the same SKU in every other material, so the line loses them.
        if self.in_run and type_key in SPEC_BOUND:
            line_attrs = [a for a in draft.line_attrs if not isinstance(a, RetiredAttribute)]
        # One spelling of the measurement-system attribute per line.
        system_name = str(_weighted(rng, MEASUREMENT_SYSTEM_NAMES))
        standards_attr = self._standards_attribute(type_key, draft)
        # A builder may state the standard its own table is (a socket screw's
        # ASME B18.3): that is the SAME attribute as the conformance draw, so
        # the two are one list of distinct values, never two entries (#497).
        stated = [a for a in line_attrs if a.name == STANDARDS_NAME]
        if stated:
            line_attrs = [a for a in line_attrs if a.name != STANDARDS_NAME]
            union = list(
                dict.fromkeys(
                    v
                    for a in (*stated, *([standards_attr] if standards_attr else []))
                    for v in (a.values or (a.value,))
                )
            )
            standards_attr = multi_attribute(STANDARDS_NAME, tuple(union))
        if standards_attr is not None:
            line_attrs = [*line_attrs, standards_attr]

        draft.type_key = type_key
        self._unique_series(draft, line_attrs)
        self._voice = voice_for(draft.brand)
        self._line_facts = {a.name: a.value for a in line_attrs}

        # The product id is built before the SKUs, because every SKU's image
        # id names it: one drawing per SKU, filed under its product.
        product_id = self.minter.product_id(brands.BY_NAME[draft.brand].code, draft.series, index)

        # Composed first, for every SKU, because whether a title needs the
        # thing that differs is a question about the LINE and cannot be
        # answered one SKU at a time.
        built: list[tuple[str, list[Attribute], float, int]] = []
        made: list[tuple[Attribute, ...]] = []
        titles: list[Title] = []
        line_system: tuple[Attribute | None] | None = None
        if len({c.system for c in draft.children}) > 1:
            raise ValueError(f"{type_key}: a product's SKUs are in one measurement system")
        published: set[str] | None = None
        for child in draft.children:
            attrs, sku_ghosts = self._sparsify(type_key, list(child.attrs), "sku")
            # A line that sells each size at several lengths (#850) publishes an attribute
            # on every SKU or on none, as its first SKU's draw decides: a corner radius
            # stated on one length of a size and not on the next would be a choice of its
            # own on the product page. Every SKU still takes its draws.
            if draft.reach > 1:
                if published is None:
                    published = {a.name for a in attrs}
                attrs = [
                    a
                    for a in child.attrs
                    if not isinstance(a, RetiredAttribute) and a.name in published
                ]
            if not attrs and not child.zero_axis:
                continue
            attrs = self._inject_defects(
                child, attrs, tuple(a for a in child.attrs if isinstance(a, RetiredAttribute))
            )
            # The measurement system is the PRODUCT's (gen#63): the first SKU's draw
            # decides whether it is published and its value, and every SKU of the
            # line carries that one attribute. The later SKUs still take their draws
            # (uncounted), so no other value in the build moves.
            drawn = self._measurement_system(child.system, system_name, count=line_system is None)
            line_system = line_system or (drawn,)
            system_attr = line_system[0]
            if system_attr is not None and not child.zero_axis:
                attrs = [*attrs, system_attr]
            # Each SKU is different from every other SKU of its brand and type.
            # A membership check, i.e. rejection: a draft whose UNSPARSIFIED
            # spec this brand has already made, or whose published spec differs
            # from one already made only by a dropped attribute, is not made.
            unsparsified = [
                a
                for a in (
                    *draft.line_attrs,
                    *([standards_attr] if standards_attr is not None else []),
                    *child.attrs,
                    *([system_attr] if system_attr is not None else []),
                )
                if not (isinstance(a, RetiredAttribute) and not a.distinguishes)
            ]
            key = self._spec_key(type_key, draft.brand, unsparsified)
            # What #497 retired still tells two specs apart while its draw kept
            # it, as it did when it was published (see :class:`.RetiredAttribute`).
            retired = [a for a in (*line_ghosts, *sku_ghosts) if a.distinguishes]
            if key in self._drawn_specs or self._differs_only_by_a_drop(
                type_key,
                draft.brand,
                [*line_attrs, *attrs, *retired],
                frozenset(a.name for a in retired if a.always),
            ):
                self._bump("spec_already_drawn")
                continue
            self._drawn_specs.add(key)
            if type_key in SPEC_BOUND:
                self._drafted_specs.add(self._draft_key(type_key, draft, child))

            sku = self.minter.new_sku()
            self._published = {a.name: a.value for a in (*line_attrs, *attrs)}
            titles.append(self._build_line_title(draft, child))
            # One draw, where the uniform multiplier this replaced drew one, so
            # every later draw (stock and on) is the draw it always was.
            sku_u = rng.random()
            shown = price.shown_price(
                self._price_draw(type_key, draft.brand, unsparsified, draft.line_attrs, sku, sku_u)
            )
            stock = rng.choices(
                (0, rng.randint(1, 40), rng.randint(40, 900)), weights=(0.08, 0.42, 0.5)
            )[0]
            built.append((sku, attrs, shown, stock))
            # A record that states no system drew no spelling of it: the truth is the plain word.
            unstated = keyword_attribute(system_name, "Metric" if child.system == "mm" else "Inch")
            made.append(self._made(type_key, draft, child, system_attr or unstated))

        # A (type, brand) that drafts line after line and makes nothing has
        # spent its spec space: after MAX_MISSES in a row it stops getting
        # products of that type (``brands.pick_brand`` excludes it).
        pair = (type_key, draft.brand)
        if not built:
            self._misses[pair] = self._misses.get(pair, 0) + 1
            if self._misses[pair] >= MAX_MISSES:
                self._exhausted.add(pair)
                self._bump("brand_type_exhausted")
            return None
        self._misses[pair] = 0

        published = [attrs for _, attrs, _, _ in built]
        titles = self._disambiguate_titles(
            titles, published, self._identifying_attribute(published), type_key
        )
        if type_key not in hammers.KINDS:
            titles = self._thin_axis_titles(product_id, titles, line_attrs, built)

        # The variant axis: what "also available in" names the siblings by.
        axis = draft.children[0].primary.name if draft.children else None
        # A zero-axis variant's values are published on its product, and its
        # spec clause still states them: a kit's sizes, a nut's width across
        # flats (#87).
        moved = draft.children[0].moved if len(draft.children) == 1 else frozenset()
        carried = [a for a in line_attrs if a.name in moved]
        siblings = [
            next((a.value for a in attrs if a.name == axis), "") for _, attrs, _, _ in built
        ]
        children: list[Sku] = []
        for (sku, attrs, shown, stock), title, truth in zip(built, titles, made, strict=True):
            # From the PUBLISHED values, after sparsity and defects, so the
            # sentence can never disagree with the record it sits on.
            values = {a.name: a.value for a in (*line_attrs, *attrs)}
            compatibility = compat.sentence_for(type_key, values) or ""
            noise_text = " ".join(
                noise.sentences(
                    type_key,
                    values,
                    sku=sku,
                    seed=self.config.seed,
                    noise=self.config.noise,
                    provenance=draft.provenance,
                    primary=values.get(axis) if axis else None,
                    siblings=siblings,
                )
            )
            part_number = mfr_part_number(self.config.seed, draft.series, sku)
            children.append(
                Sku(
                    sku=sku,
                    title=title.text,
                    description=self._build_description(
                        draft, title, [*carried, *attrs], part_number
                    ),
                    attributes=tuple(attrs),
                    price_usd=shown,
                    stock=stock,
                    image_id=image_id_for(type_key, product_id, sku),
                    compatibility=compatibility,
                    noise=noise_text,
                    copy=self._description_copy(draft, [*carried, *attrs]),
                    mfr_part_number=part_number,
                    made=truth,
                    pricing_unit=pricing_unit_for(values.get("Units per Pack")),
                )
            )
            self._bump("skus")

        line_attrs = self._repeat_a_pair(product_id, line_attrs)
        parent_title = product_name(
            draft.brand, draft.series, draft.item, STANDARDS_FAMILY[type_key]
        )
        return ProductLine(
            product_id=product_id,
            type_key=type_key,
            title=parent_title,
            brand=draft.brand,
            series=draft.series,
            category=draft.category,
            attributes=tuple(line_attrs),
            children=tuple(children),
            dimension_provenance=draft.provenance,
            # A grouped card shows its first variant's drawing until one is
            # selected; the product has no drawing of its own to disagree.
            image_id=children[0].image_id,
            drawing=drawing_for(type_key),
            type_label=label_for(type_key),
        )

    def _price_draw(
        self,
        type_key: str,
        brand: str,
        attributes: list[Attribute],
        line_attributes: list[Attribute],
        sku: str,
        sku_u: float,
    ) -> price.Draw:
        """What a SKU's shown price is computed from (:mod:`.price`), read off
        its unsparsified attributes, so a dropped or defective published value
        never moves its price. Its group (:func:`.price.group_draw`) is read
        off the line attributes sparsity never drops."""
        model = price.model_for(type_key)
        facts = {a.name: a for a in attributes}
        material = price.material_of(type_key, facts)
        pack = None
        if model.pack_attribute is not None and model.pack_attribute in facts:
            pack = facts[model.pack_attribute].value_num
        key = price.price_key(type_key, facts)
        struct = price.structure(
            model,
            key,
            material,
            brands.tier_of(brand, type_key),
            pack,
            price.length_of(facts) if type_key in price.LENGTH_HELD else None,
            facts[model.option_attribute].value if model.option_attribute in facts else None,
        )
        seed = self.config.seed
        always = self._always_published(type_key)
        group_u = price.group_draw(
            seed,
            type_key,
            brand,
            (
                a
                for a in line_attributes
                if a.name in always or (isinstance(a, RetiredAttribute) and a.always)
            ),
        )
        size_u = price.size_draw(seed, type_key, key, material)
        return price.Draw(model, struct, group_u, sku_u, price.ending_draw(seed, sku), size_u)
