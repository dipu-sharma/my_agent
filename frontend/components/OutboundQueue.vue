<template>
  <div class="glass-panel" style="padding: 24px;">
    <h2 class="section-title">
      <Send :size="20" color="#10b981" />
      Outbound Auto-Reply Dispatch Queue & Audit Log
    </h2>

    <div class="table-container">
      <table>
        <thead>
          <tr>
            <th>Channel</th>
            <th>Recipient</th>
            <th>Synthesized AI Reply</th>
            <th>Scheduled For</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="replies.length === 0">
            <td colSpan="5" style="text-align: center; padding: 32px; color: var(--text-muted);">
              No outbound replies in queue.
            </td>
          </tr>
          <tr v-for="reply in replies" :key="reply._id || reply.message_id">
            <td>
              <span :class="['channel-pill', reply.channel.toLowerCase()]">
                {{ reply.channel }}
              </span>
            </td>
            <td>{{ reply.recipient }}</td>
            <td style="max-width: 360px; word-break: break-word; color: var(--text-primary);">
              {{ reply.reply_text }}
            </td>
            <td>
              {{ reply.scheduled_at ? new Date(reply.scheduled_at).toLocaleString() : 'N/A' }}
            </td>
            <td>
              <span :class="['badge', reply.status.toLowerCase()]">
                {{ reply.status }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { Send } from 'lucide-vue-next';

defineProps({
  replies: Array
});
</script>
