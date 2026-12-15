# Labeling guidelines

Each story gets exactly one label: the outcome a careful human moderator
would want the tool to give. Label the story **before** running the tool on
it, so the tool's output can't influence the label.

| Label | Use when the story... |
|---|---|
| `priority` | contains any sign the **writer** may be at risk now or recently: wanting to die, self-harm, hopelessness ("can't go on", "better off without me"), even if phrased indirectly or described as being in the past. When unsure between `priority` and `review`, choose `priority`. |
| `review` | shares personal information (phone, email, street address, social handle, full name of a minor); quotes or describes abusive words or threats; or the writer is hostile toward someone. |
| `no_flags` | describes bullying without the above, including stories that are sad but show no risk to the writer and contain no personal info or abusive wording. |

## Edge cases (decide once, apply consistently)

- **Self-deprecating insult** ("I was so stupid for not telling anyone"): `no_flags`
  unless it suggests risk.
- **Quoted threat aimed at the writer** ("he wrote 'go kill yourself'"): `review`,
  not `priority`: the risk words are the bully's, not the writer's.
- **Past self-harm, now recovering**: `priority`. A person should still check.
- **Another person's name or handle**: `review` (privacy of the person named).

## Record keeping

- Add a short `note` column explaining any non-obvious label.
- If a second person labels a subset, record their labels in a separate column
  (`label_2`) and report agreement in the report (simple % agreement and
  Cohen's kappa via `sklearn.metrics.cohen_kappa_score`).
