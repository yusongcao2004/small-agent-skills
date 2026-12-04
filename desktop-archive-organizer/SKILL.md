---
name: desktop-archive-organizer
description: Inspect a desktop, propose a place for each item in one archive, and carry out the moves the user requests.
---

# Archive a desktop

## Make an inventory

Use the directory the user selected. Set `DESKTOP_DIR` to its absolute path for this read-only macOS command. With the variable unset, it inspects the current user's Desktop.

```sh
(
  desktop="${DESKTOP_DIR-${HOME:?Set HOME or DESKTOP_DIR}/Desktop}"
  case "$desktop" in
    /*) ;;
    *) printf '%s\n' 'The desktop path must be absolute.' >&2; exit 1 ;;
  esac
  if [ ! -d "$desktop" ]; then
    printf 'Cannot inspect directory: %s\n' "$desktop" >&2
    exit 1
  fi
  find -H "$desktop" -mindepth 1 -maxdepth 1 -exec file -h {} +
)
```

This also lists hidden entries. A link selected as the desktop stands for its directory. Links inside that directory appear as individual items. Use the listing for inspection only. A filename can contain a newline, so obtain move arguments directly from directory entries. If the inventory fails, report the error before planning moves.

## Decide what belongs together

Start with the names people already use for their work. For example, a drawing, its printable export and a photo of the finished piece may belong in one folder. Look one level inside a folder or read a short excerpt from a document when its name leaves doubt. Leave an item with an unclear purpose in place and flag it for the user.

Choose one archive on the desktop and name its folders in the user's language. Reuse an existing archive if it fits. Check that the archive and each destination folder are ordinary directories inside the chosen desktop. A link could otherwise send files elsewhere.

List each proposed move with its destination. Name any exceptions. Normally leave hidden entries, mounted volumes, application bundles and cloud placeholders where they are. Treat a project directory as one item so its internal paths stay together. For an inspection or preview request, finish by showing the plan.

## Carry out the requested moves

Work from the agreed list. Exclude the archive from its own contents. If there are no moves, report that and finish. Create only the folders needed for the listed items. Pass each source and destination as a separate, quoted path. Choose an unused destination name for a collision, including a dangling link. Use a move operation that refuses to overwrite an existing item.

Check each move at both ends. The source entry should be gone and the item should appear at the exact destination. If a move fails or is skipped, leave the remaining items in place and identify which moves succeeded. Finish with the archive path, its folders and the items still on the desktop.
