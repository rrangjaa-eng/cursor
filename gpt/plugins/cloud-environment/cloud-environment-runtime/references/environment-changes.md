# Change an environment

## Unblock the current task

Use `cloud_environment.request_changes` when offered to propose repository, HTTP access, runtime variable, or network secret changes for the running machine. Explain what the change enables and request the owner's approval. Omit `environment_id` for the current instance, or pass another managed instance ID selected in this chat. When the tool is unavailable, the user can edit the running environment from its settings in the Codex desktop chat when offered.

- Each supplied category replaces its contents. Omit unchanged categories. If you cannot identify which entries to keep, ask before proposing a change.
- Use existing vault references for credentials. Network credentials need both a matching allowed domain and a network policy that permits it. For a blocked destination, [check which policy applies](networking.md#when-the-request-fails) before changing settings. If the grant is outside the environment's published policy, a source configuration editor can review it and, when offered, add it in the running chat’s desktop settings.
- If confirmation is pending, continue independent work. If a save is uncertain, verify the settings on the selected instance before resubmitting. After a confirmed save, check the observed revision and any failure with `cloud_environment.environment_status` if it covers the target instance. Use the [readiness checks](networking.md#check-which-policy-applies) before relying on a changed setting. Retry on the target with a fresh connection or process.

## Change what future tasks receive

In a regular chat, **Apply to this chat** updates the running instance. **Update environment** or **Save for future chats** can reuse the applied settings. Neither action shares personal binding values or captures files you edited or packages you installed in that chat. Prepare reusable files and tools in a setup chat.

Check who owns the destination before recommending a save. A Default chat can create or update a private copy. An editor's **Update environment** can change the shared source immediately, even if a private copy has the same name. If the user wants a private copy and you cannot confirm the destination is private, stop. Review conflicts before choosing **Override and save**. If no reuse action is available, use environment setup.

In a setup chat, follow the Cloud Environment Onboarding plugin’s `setup` skill when offered. Read the current draft before editing. Where supported, propose a network mode or domains for the user to review. Have the user enter secret values only in settings.

When the draft tool supports repositories, use existing checkouts and clone missing required repos. Inspect all project checkouts, then save the full list with `update_environment_config_draft`, one entry per repo.

Saving a draft with the tool does not run the install script or publish the setup. In the setup editor, **Apply to this chat** saves draft edits and can update the setup machine. Test the changed access and prepare the files or tools there. Keep personal credentials and private files out of the snapshot.

Once setup is idle and the user has reviewed the settings, have them choose **Save for future chats** and wait for publication to finish. This publishes the configuration and a snapshot of the setup machine. Other running chats keep their version. Verify the expected files or tools in a new chat using the saved environment. A matching version alone cannot confirm installation or restoration.

