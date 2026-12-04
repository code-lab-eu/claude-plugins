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

### Element type of an array in `@param` and `@return`

- Form: `X[]` for an array of one type, such as `int[]` or
  `\Drupal\node\NodeInterface[]`; otherwise `array`, with the structure
  described in the text below the tag. Not the PHPStan forms `list<int>`,
  `array<string, mixed>` or `array{...}`.
- Standard: none on the choice;
  https://project.pages.drupalcode.org/coding_standards/php/documentation/#data-types-in-documentation
  makes the PHPDoc type syntax documented by PHPStan the reference, which allows
  both forms, and shows neither.
- Count: core 11.4.14, test code excluded: `@return X[]` 527 to 14
  `@return list<`, 53 `@return array<` and 7 `@return array{`; `@param X[] $`
  430 to 31 `@param list<`; `@param array $` 2437 to 78 `@param array<` and 12
  `@param array{`.
- Command, from a site root with core in `web/core`, once per pattern:
  `rg --no-ignore -c -e '\* @return [a-zA-Z\\]+\[\]' web/core --glob '*.php' --glob '!**/tests/**' --glob '!**/Tests/**' | awk -F: '{s+=$2} END{print s+0}'`;
  the other patterns are `\* @return list<`, `\* @return array<`,
  `\* @return array\{`, `\* @param [a-zA-Z\\]+\[\] \$`, `\* @param list<`,
  `\* @param array \$`, `\* @param array<` and `\* @param array\{`.
