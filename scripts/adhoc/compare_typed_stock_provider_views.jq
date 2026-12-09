# Cross-check a typed provider stock across its two original views and native audit, MIM #1895, 2026-12-09.
# jq -ne --argjson id 241 --slurpfile solutions solutions.json --slurpfile media media_detailed.json
#   --rawfile audit mediadive_nested_solution_identity.tsv -f this-file. Output identifies scope and counts only.
def mentions:
  . as $parent | (.recipe // [] | to_entries[]) as $slot
  | select($slot.value.solution_id == $id)
  | {key:("mediadive.solution:" + ($parent.id|tostring) + "#recipe/" + ($slot.key+1|tostring)),
     value:$slot.value};
def same_rows:
  group_by(.key) | map(if (map(.value) | unique | length) == 1 then .[0] else error("inconsistent occurrence") end);
($id|tostring) as $number | ("mediadive.solution:" + $number) as $child_id
| $solutions[0] as $catalog | $catalog[$number] as $child
| [$catalog[]|mentions] as $original
| [$media[0][]|.solutions[]?] as $embedded
| [$embedded[]|mentions] as $repeated
| [$embedded[]|select(.id==$id and has("recipe"))] as $copies
| ($audit|split("\n")|map(select(length>0)|split("\t"))) as $tsv | $tsv[0] as $header
| [$tsv[1:][] | select(.[$header|index("retained_identifier")] == $child_id)
   | if .[$header|index("disposition")] == "native_reference_retained"
     then {key:.[$header|index("source_assertion_id")], value:(.[$header|index("source_record")]|fromjson)}
     else error("unexpected native reference disposition") end] as $native
| if $child.id!=$id or ($copies|length)==0 or any($copies[]; .!=$child)
     or ($original|length)==0 or ($original|sort_by(.key))!=($original|same_rows)
     or ($original|same_rows)!=($repeated|same_rows) or ($original|same_rows)!=($native|sort_by(.key))
     or any($original[]; .value.solution!=$child.name or .value.compound_id!=null)
  then error("stock identity or original occurrence disagrees")
  else {child:$child_id, coordinates:($original|length), parents:($original|map(.key|split("#")[0])|unique|length),
        embedded_mentions:($repeated|length), complete_embedded_definitions:($copies|length),
        native_reference_rows:($native|length),
        exact_title_ids:([$catalog[]|select(.name==$child.name)|.id]|sort)}
  end
