# Independently rejoin the two frozen provider views for MIM #1889 (2026-12-09).
# Run jq -ne --slurpfile solutions solutions.json --slurpfile media media_detailed.json
#   --rawfile audit mediadive_nested_solution_identity.tsv -f this-file.
# Output counts and source IDs only. Complete original rows and definitions are compared in memory.
def coordinates:
  . as $p
  | (.recipe // [] | to_entries[]) as $row
  | select($row.value.solution_id == 777)
  | {parent:$p.id, position:($row.key + 1), source_row:$row.value};
def keyed:
  sort_by(.parent, .position) | group_by([.parent, .position])
  | map(if (map(.source_row) | unique | length) == 1 then .[0] else error("conflicting embedded row") end);
def selected_audit:
  split("\n") | map(select(length > 0) | split("\t")) | .[0] as $header
  | ($header | index("retained_identifier")) as $id
  | ($header | index("source_assertion_id")) as $loc
  | ($header | index("source_record")) as $record
  | ($header | index("disposition")) as $vote
  | [.[] | select(.[$id] == "mediadive.solution:777") |
     if .[$vote] == "native_reference_retained"
     then {key:.[$loc], value:(.[$record] | fromjson)} else error("differently scoped native observation") end];

$solutions[0] as $original | $original["777"] as $child
| [$original[] | coordinates] as $standalone
| [$media[0][] | .solutions[]?] as $embedded
| [$embedded[] | coordinates] as $references
| [$original[] | select(.name == $child.name) | .id] | sort as $homonyms
| [$embedded[] | select(.id == 777 and has("recipe"))] as $definitions
| ($audit | selected_audit) as $audited
| ($standalone | map({key:("mediadive.solution:" + (.parent|tostring) + "#recipe/" + (.position|tostring)),
                       value:.source_row})) as $expected_audit
| if $child.id != 777 or ($standalone|length) != 178
     or ($standalone|keyed) != ($references|keyed)
     or ($standalone|keyed|length) != ($standalone|length)
     or ($definitions|length) == 0 or any($definitions[]; . != $child)
     or ($audited | sort_by(.key)) != ($expected_audit | sort_by(.key))
     or any($standalone[]; .source_row.solution != $child.name or .source_row.compound_id != null)
     or ($homonyms|length) != 7
  then error("the provider-defined stock or its coordinate coverage differs")
  else {source_id:777, coordinates:($standalone|length), parents:($standalone|map(.parent)|unique|length),
        embedded_parent_row_mentions:($references|length), distinct_embedded_coordinates:($references|keyed|length),
        complete_embedded_child_definitions:($definitions|length), matched_native_audit_positions:($audited|length),
        exact_name_provider_ids:$homonyms}
  end
