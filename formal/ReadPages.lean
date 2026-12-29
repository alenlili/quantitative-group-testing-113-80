import Routing

/- Parse the concrete compact output with the same reader as replay.
   This diagnostic does not evaluate Data.check or prove a negative. -/
def main (args : List String) : IO Unit := do
  let [file] := args | throw (IO.userError "expected one report")
  let some t := QGT.Routes.parse (← IO.FS.readFile file)
    | throw (IO.userError "invalid page")
  IO.println s!"parsed {t.seven.length} {t.six.length} {t.five.length}"
