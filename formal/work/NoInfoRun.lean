import Lean

/- The pinned upstream proof uses this same command-processing technique to
   discard language-server information while retaining all proof/kernel checks. -/
open Lean Elab Command
namespace NoInfoRun

def checksum (bytes : ByteArray) : UInt32 :=
  bytes.foldl (fun h b => (h ^^^ b.toUInt32) * 16777619) 2166136261

def runCommands (text : String) (fileName : String) : CommandElabM Unit := do
  let ictx := Parser.mkInputContext text fileName
  let cancelTk? := (← read).cancelTk?
  let outerMsgs := (← get).messages
  let outerInfo := (← get).infoState.enabled
  modify fun s => { s with infoState.enabled := false }
  let mut tasks := (← get).snapshotTasks
  let mut ps : Parser.ModuleParserState := {}
  for _ in [0:text.utf8ByteSize + 1] do
    let s ← get
    let scope := s.scopes.head!
    let pmctx : Parser.ParserModuleContext :=
      { env := s.env, options := scope.opts, currNamespace := scope.currNamespace, openDecls := scope.openDecls }
    let beginPos := ps.pos
    let (cmd, ps', parseMsgs) := Parser.parseCommand ictx pmctx ps .empty
    ps := ps'
    if Parser.isTerminalCommand cmd then
      let mut msgs := parseMsgs
      unless cmd.isOfKind ``Parser.Command.eoi do
        msgs := msgs.add { fileName, pos := ictx.fileMap.toPosition beginPos, severity := .error,
                           data := "#run_noinfo: import or exit is not permitted in a body" }
      let diagnostics ← Language.Snapshot.Diagnostics.ofMessageLog msgs
      tasks := tasks.push (.finished none (.mk { diagnostics } #[]))
      break
    set { s with messages := {}, snapshotTasks := #[] }
    withReader (fun _ => { fileName, fileMap := ictx.fileMap, cmdPos := beginPos, snap? := none, cancelTk? }) do
      withLoggingExceptions (getResetInfoTrees *> elabCommandTopLevel cmd)
    let s ← get
    let diagnostics ← Language.Snapshot.Diagnostics.ofMessageLog (parseMsgs ++ s.messages)
    tasks := tasks.push (.finished none (.mk { diagnostics } #[])) ++ s.snapshotTasks
    liftIO do
      IO.eprintln s!"CHECKED_COMMAND {fileName}:{(ictx.fileMap.toPosition beginPos).line}"
      (← IO.getStderr).flush
  discard getResetInfoTrees
  modify fun s => { s with messages := outerMsgs, snapshotTasks := tasks, infoState.enabled := outerInfo }

syntax (name := runFile) "#run_noinfo " str num num : command
@[command_elab runFile] def elabRun : CommandElab := fun stx => do
  let some file := stx[1].isStrLit? | throwError "expected file name"
  let some n := stx[2].isNatLit? | throwError "expected byte length"
  let some h := stx[3].isNatLit? | throwError "expected checksum"
  let text ← IO.FS.readFile file
  unless text.utf8ByteSize == n && (checksum text.toUTF8).toNat == h do
    throwError "proof body integrity check failed"
  runCommands text file
end NoInfoRun
