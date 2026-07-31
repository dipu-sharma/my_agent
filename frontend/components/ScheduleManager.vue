<template>
  <div style="display: grid; grid-template-columns: 1fr 2fr; gap: 24px;">
    <div class="glass-panel" style="padding: 24px;">
      <h3 class="section-title">Select Channel Policy</h3>
      <div style="display: flex; flex-direction: column; gap: 10px;">
        <button
          v-for="ch in channels"
          :key="ch"
          :class="['btn', { 'btn-primary': selectedChannel === ch }]"
          :style="{
            justifyContent: 'flex-start',
            background: selectedChannel === ch ? undefined : 'var(--bg-secondary)',
            color: selectedChannel === ch ? '#fff' : 'var(--text-secondary)',
          }"
          @click="selectedChannel = ch"
        >
          <span :class="['channel-pill', ch.toLowerCase()]">{{ ch }}</span>
        </button>
      </div>
    </div>

    <div class="glass-panel" style="padding: 24px;">
      <h2 class="section-title">
        <Clock :size="20" color="#06b6d4" />
        Schedule & Time Window Configuration ({{ selectedChannel }})
      </h2>

      <form @submit.prevent="handleSave">
        <div class="form-group">
          <label>Auto-Reply Policy Mode</label>
          <select v-model="autoReplyMode">
            <option value="SCHEDULED">SCHEDULED (Time Windows + Delay Jitter)</option>
            <option value="INSTANT">INSTANT (Immediate Response)</option>
            <option value="OFF">OFF (Disable Auto-Replies)</option>
          </select>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px;">
          <div class="form-group">
            <label>Min Delay Jitter (Seconds)</label>
            <input type="number" v-model="minDelay" />
          </div>
          <div class="form-group">
            <label>Max Delay Jitter (Seconds)</label>
            <input type="number" v-model="maxDelay" />
          </div>
        </div>

        <div class="form-group">
          <label>Blacklisted Contacts / Emails (Comma separated)</label>
          <input
            type="text"
            placeholder="e.g. spam@domain.com, +1234567890"
            v-model="blacklisted"
          />
        </div>

        <button type="submit" class="btn btn-primary">
          <Save :size="18" /> Save Policy Settings
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { Clock, Save } from 'lucide-vue-next';

defineProps({
  policies: Array
});

const emit = defineEmits(['save-policy']);

const selectedChannel = ref('WHATSAPP');
const autoReplyMode = ref('SCHEDULED');
const minDelay = ref(60);
const maxDelay = ref(300);
const blacklisted = ref('');
const channels = ['WHATSAPP', 'TELEGRAM', 'GMAIL', 'OUTLOOK'];

const handleSave = () => {
  emit('save-policy', {
    user_id: 'default_user',
    channel: selectedChannel.value,
    enabled: true,
    auto_reply_mode: autoReplyMode.value,
    delay_rule: {
      min_delay_seconds: parseInt(minDelay.value),
      max_delay_seconds: parseInt(maxDelay.value),
      apply_random_jitter: true,
    },
    blacklisted_senders: blacklisted.value.split(',').map((s) => s.trim()).filter(Boolean),
  });
};
</script>
