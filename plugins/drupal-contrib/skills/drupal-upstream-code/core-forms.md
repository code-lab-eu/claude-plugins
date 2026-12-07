# Counted core forms

Each entry settles one problem: the form to use, the written standard that
settles it, or else the count in core that does. Use a listed form as it is.
Recount it only when the core version in use is higher than the entry's, with
the entry's command and scope, and give the updated entry in the precedent
report.

### Order of `@internal` and `@see` in a method docblock

- Form: `@internal` first, as in
  `core/lib/Drupal/Core/Routing/UrlGenerator.php:441-443` and
  `core/lib/Drupal/Core/Database/Connection.php:1393-1397` (blank line between
  the tags).
- Standard: none; the order of documentation sections in
  https://project.pages.drupalcode.org/coding_standards/php/documentation/#order-of-documentation-sections
  does not list `@internal`.
- Count: 20 to 10, core 11.4, method docblocks (functions in a class, interface,
  trait or enum) that carry both tags, test code excluded; 5 of the 10 are in
  `core/lib/Drupal/Core/Database/StatementIteratorTrait.php`. Functions outside
  a class have no majority (2 to 3).
- Command: PHP tokenizer probe over the docblocks directly before a function;
  the probe was not kept.

### Static method passed as the callback of `array_map()`

- Form: `[X::class, 'method']`, as in
  `core/modules/layout_builder/src/Section.php:388` and
  `core/modules/layout_builder/src/Entity/LayoutBuilderEntityViewDisplayStorage.php:38`.
- Standard: none; the API documentation standards do not cover callable syntax.
- Count: 10 to 9 string `'\X::method'` and 1 first-class callable
  (`core/modules/package_manager/src/ComposerInspector.php:330`), core 11.4,
  test code excluded.
- Command: not recorded.

### Message of a deprecated optional argument that becomes required

- Form:
  `Calling X() without the $y argument is deprecated in drupal:A and it will be required in drupal:B. See https://www.drupal.org/node/N`,
  as in `core/modules/editor/src/EditorController.php:18` and
  `core/modules/editor/src/Element.php:25`.
- Standard: not checked; the deprecation how-to page on drupal.org returned 404
  (2026-11-26).
- Count: 39 "and it will be required in", 19 "and will be required in", 1 "and
  the argument will be required in", 1 "and is required in" (4 "and it will
  throw an error in" are a different case), core 11.4.13.
- Command:
  `grep -rhoE "argument is deprecated in drupal:[0-9.]+ and [a-z ]+ in" web/core --include=*.php | sed -E 's/[0-9.]+//' | sort | uniq -c`

### Narrowed return type on an override

- Form: a full docblock without `{@inheritdoc}`, with the summary, `@param` and
  `@return` written out.
- Standard:
  https://project.pages.drupalcode.org/coding_standards/php/documentation/#inheritdoc-documentation-inheritance
  allows `{@inheritdoc}` only when the documentation is exactly the same as the
  parent's, and as the only line in the docblock.
- Count: not needed; the standard settles it. Core 12.0-dev (`main`, 2026-12-04)
  has 30 docblocks in `core/lib` and `core/modules/*/src` with `@return` after
  `{@inheritdoc}`, such as
  `core/lib/Drupal/Core/TypedData/Plugin/DataType/Language.php:35-40`; they
  deviate from the standard and are not a precedent.
- Command:
  `git grep -h -A3 '{@inheritdoc}' -- 'core/lib/*.php' 'core/modules/*/src/*.php' | grep -c -E '^\s*\* @return'`

### Type of a variable whose value comes from an untyped source

- Form: `assert($var instanceof \X);` on the line directly below the assignment,
  such as for a value read from the form state; for an array, an inline
  `/** @var \X[] $var */` on the line above, as in the next entry. This is the
  minority form, chosen because it is checked at runtime and its share grows: a
  recount that still finds inline `@var` in the majority does not change it.
- Standard: none on the choice; the inline `@var` paragraph at the end of
  https://project.pages.drupalcode.org/coding_standards/php/documentation/#in-line-code-comments
  shows `@var` for a variable whose type is known better than the code shows,
  and does not mention `assert()`.
- Count: core 11.4.14, test code excluded: 152 `assert($var instanceof` to 853
  inline `/** @var \X $var */`. In core's history, `assert()` went from 53
  (9.0.0) to 144 (11.3.0) and 165 (`main`, 2026-12-07), against 527, 833 and 795
  `@var`.
- Command, from a site root with core in `web/core`, once per pattern:
  `rg --no-ignore -c -e '^\s*/\*\* @var \\[\w\\]+ \$\w+ \*/' web/core --glob '*.php' --glob '!**/tests/**' --glob '!**/Tests/**' | awk -F: '{s+=$2} END{print s+0}'`;
  the other pattern is `assert\(\$[\w>-]+ instanceof `.

### Element type of an array in `@param`, `@return` and `@var`

- Form: `X[]` for an array of one type, such as `int[]` or
  `\Drupal\node\NodeInterface[]`; otherwise `array`, with the structure
  described in the text below the tag. Not the PHPStan forms `list<int>`,
  `array<string, mixed>` or `array{...}`.
- Standard: none on the choice;
  https://project.pages.drupalcode.org/coding_standards/php/documentation/#data-types-in-documentation
  makes the PHPDoc type syntax documented by PHPStan the reference, which allows
  both forms, and shows neither.
- Count: core 11.4.14, test code excluded: `@return X[]` 540 to 14
  `@return list<`, 53 `@return array<` and 7 `@return array{`; `@param X[] $`
  439 to 31 `@param list<`; `@param array $` 2437 to 78 `@param array<` and 12
  `@param array{`; inline `/** @var X[] $` 91 to 1 `/** @var list<`, 7
  `/** @var array<` and 5 `/** @var array{`.
- Command, from a site root with core in `web/core`, once per pattern:
  `rg --no-ignore -c -e '\* @return [\w\\]+\[\]' web/core --glob '*.php' --glob '!**/tests/**' --glob '!**/Tests/**' | awk -F: '{s+=$2} END{print s+0}'`;
  the other patterns are `\* @return list<`, `\* @return array<`,
  `\* @return array\{`, `\* @param [\w\\]+\[\] \$`, `\* @param list<`,
  `\* @param array \$`, `\* @param array<`, `\* @param array\{`,
  `/\*\* @var [\w\\]+\[\] \$`, `/\*\* @var list<`, `/\*\* @var array<` and
  `/\*\* @var array\{`.
