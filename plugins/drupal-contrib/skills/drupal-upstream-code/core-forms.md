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

- Form: `{@inheritdoc}`, a blank line, and `@return` with the narrowed type and
  its description, as in
  `core/lib/Drupal/Core/TypedData/Plugin/DataType/Language.php:35-40`.
- Standard: not applied; see the next entry.
- Count: core 12.0-dev (`main`, 2026-12-04) has 30 docblocks in `core/lib` and
  `core/modules/*/src` with `@return` after `{@inheritdoc}`.
- Command:
  `git grep -h -A3 '{@inheritdoc}' -- 'core/lib/*.php' 'core/modules/*/src/*.php' | grep -c -E '^\s*\* @return'`

### Text after `{@inheritdoc}`

- Form: when the parent's documentation applies, `{@inheritdoc}`, a blank line,
  and the text or tags the override adds, as in
  `core/lib/Drupal/Component/Serialization/Json.php:11-15` and
  `core/lib/Drupal/Core/Asset/AssetDumper.php:26-32`. A review does not flag
  this form. This is the minority form, chosen because a full docblock copies
  the parent's documentation, and the copy goes stale when the parent changes.
- Standard: not applied.
  https://project.pages.drupalcode.org/coding_standards/php/documentation/#inheritdoc-documentation-inheritance
  says of `{@inheritdoc}`: "This must be the only line in the docblock." Core
  reviewers and Coder do not enforce it, and
  https://www.drupal.org/node/1994890, which would allow the text, is open
  (2026-12-18).
- Count: core 12.0-dev (`main`, 2026-12-04), `core/lib` and
  `core/modules/*/src`: 17240 docblocks with `{@inheritdoc}` alone, 232 with
  more text.
- Command, from a core checkout:
  `git ls-files -z 'core/lib/*.php' 'core/modules/*/src/*.php' | xargs -0 perl -0777 -ne 'while (m{/\*\*(?:(?!\*/).)*?\{\@inheritdoc\}(?:(?!\*/).)*\*/}gs) { $& =~ m{\A/\*\*\s*\*\s*\{\@inheritdoc\}\s*\*/\z} ? $a++ : $e++ } END { print "$a $e\n" }' | awk '{a+=$1; e+=$2} END {print a, e}'`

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

### Summary line of a test method docblock

- Form: "Tests" and what the method tests, such as "Tests the langcode argument
  of entityById and entityByUuid.", as in
  `core/tests/Drupal/KernelTests/Core/Entity/ContentEntityCacheTest.php:53`.
- Standard: the third person verb only;
  https://project.pages.drupalcode.org/coding_standards/php/documentation/#classes-and-namespaces
  says "Use a third person verb to start the summary of a class, interface, or
  method." The PHPUnit tests section and https://www.drupal.org/node/2116043 do
  not name the verb for a test method.
- Count: core 11.5.1, docblocks directly before a `public function test` method
  in `*Test.php` files: "Tests" 9402 of 10718, then "Test" 342, "Confirms" 140,
  "Ensures" 139, "Checks" 85, "Ensure" 70, "Verifies" 61.
- Command, run in `web/core`:
  `find . -name '*Test.php' -print0 | xargs -0 perl -0777 -ne 'while (m{/\*\*\s*\n\s*\*\s+(\S+)(?:(?!\*/).)*\*/\s*\n(?:\s*#\[[^\n]*\n)*\s*public function test}gs) { print "$1\n" }' | sort | uniq -c | sort -rn`

### Order of `__construct()` and `create()`

- Form: `__construct()` first, then `create()`, as in
  `core/modules/navigation/src/Plugin/TopBarItem/PageActions.php:43,56` and
  `core/modules/rest/src/Plugin/ResourceBase.php:57,66`.
- Standard: none.
- Count: core 11.5.0, test code excluded, classes with
  `create(ContainerInterface` and `__construct()`: 352 to 22.
- Command, run in `web/core`:
  `grep -rl 'public static function create(ContainerInterface' lib modules --include=*.php | grep -vi /tests/ | while read f; do k=$(grep -n 'public function __construct(' "$f" | head -1 | cut -d: -f1); c=$(grep -n 'public static function create(ContainerInterface' "$f" | head -1 | cut -d: -f1); [ -n "$k" ] && { [ "$k" -lt "$c" ] && echo construct || echo create; }; done | sort | uniq -c`

### Docblock on a constructor with promoted properties

- Form: no docblock, as in
  `core/modules/field/src/Plugin/Validation/Constraint/NoFieldItemsExistWithHigherCardinalityValidator.php:38`
  and `core/modules/locale/src/Hook/LocaleCronHooks.php:21`, both added in 2026.
  A docblock is added only for what the signature does not say, such as a
  parameter that needs an explanation.
- Standard: optional since
  https://git.drupalcode.org/project/coding_standards/-/work_items/2140961
  (closed 2023-08-29);
  https://project.pages.drupalcode.org/coding_standards/php/documentation/#classes-and-namespaces
  says "All classes and all of their methods (including private methods but
  excluding constructors) must be documented". Coder does not require a
  constructor docblock (https://www.drupal.org/project/coder/issues/3400560).
- Count: core 12.0-dev (`main`, 2026-12-04), test code excluded, constructors
  with at least one promoted parameter in files added since 2023-08-29: 260
  without a docblock to 192 with; in files added since 2026-03-03, 73 to 27. All
  of core, older code included, has 446 to 1212.
- Command, from a core checkout:
  `git log --diff-filter=A --since=2023-08-29 --name-only --format= -- 'core/lib/*.php' 'core/modules/*.php' | grep -v -e /tests/ -e /Tests/ | sort -u | while read f; do [ -f "$f" ] && printf '%s\0' "$f"; done | xargs -0 perl -0777 -ne 'while (m{((?:/\*\*(?:(?!\*/).)*\*/\s*)?)(?:\#\[[^\n]*\n\s*)*(?:public|protected|private)\s+function\s+__construct\s*\(((?:[^()]|\((?2)\))*)\)}gs) { ($d, $p) = ($1, $2); next unless grep { /^\s*(?:#\[[^\]]*\]\s*)*(?:public|protected|private|readonly)\b/ } split /,(?![^()\[]*[)\]])/, $p; print $d ne "" ? "docblock\n" : "none\n" }' | sort | uniq -c`

### Description of an `@throws` tag

- Form: the exception class on the `@throws` line, and on the next line,
  indented by two spaces, a sentence that says when the exception is thrown, as
  in `core/lib/Drupal/Core/Entity/EntityStorageInterface.php:106-107`. Leave the
  description out only when the class name already says it.
- Standard:
  https://project.pages.drupalcode.org/coding_standards/php/documentation/#throws-thrown-exceptions
  says "Put explanations in starting on the next line, but only if they tell you
  something useful that is not conveyed by the name of the class."
- Count: core 11.5.0, test code excluded: 728 of 943 `@throws` tags have a
  description.
- Command, run in `web/core`:
  `find lib modules -name '*.php' -not -path '*/tests/*' -not -path '*/Tests/*' -print0 | xargs -0 cat | perl -ne 'if ($p) { $t++; $d++ if /^\s*\*\s{3}\S/; $p = 0 } $p = 1 if /^\s*\*\s*\@throws\s/; END { print "$d of $t\n" }'`

### Comment that suppresses a PHPStan error

- Form: `// @phpstan-ignore <identifier>` on the line before the statement, with
  no reason in parentheses, as in `core/includes/common.inc:296`
  (`// @phpstan-ignore function.deprecated`). Before a function, the comment
  sits between its docblock and the function, as in
  `core/modules/system/system.module:330`; the 3 comments in that position in
  core are `// @phpstan-ignore-next-line`, all for the same deprecation, and the
  identifier form is used there too, because `-next-line` suppresses every error
  on the line.
- Standard: none;
  https://project.pages.drupalcode.org/coding_standards/php/documentation/ names
  PHPStan only for the PHPDoc type syntax, not for ignore comments.
- Count: core 11.5.0, test code excluded: `// @phpstan-ignore <identifier>` 46
  to 10 `// @phpstan-ignore-next-line`, 0 `// @phpstan-ignore-line`, 0 with a
  parenthesised reason.
- Command, from a site root with core in `web/core`, once per pattern:
  `rg --no-ignore -c -e '// @phpstan-ignore [a-zA-Z]' web/core --glob '*.php' --glob '*.module' --glob '*.inc' --glob '*.install' --glob '!**/tests/**' --glob '!**/Tests/**' | awk -F: '{s+=$2} END{print s+0}'`;
  the other patterns are `// @phpstan-ignore-next-line`,
  `// @phpstan-ignore-line` and `// @phpstan-ignore [a-zA-Z][^ ]* \(`.
