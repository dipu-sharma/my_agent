<template>
  <div class="stats-grid">
    <div v-for="(card, i) in cards" :key="i" class="glass-panel stat-card">
      <div class="stat-icon" :style="{ backgroundColor: `${card.color}15`, color: card.color }">
        <component :is="card.icon" :size="24" />
      </div>
      <div>
        <div class="stat-value">{{ card.value }}</div>
        <div class="stat-label">{{ card.label }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { MessageSquare, Clock, CheckCircle2, ShieldCheck } from 'lucide-vue-next';

const props = defineProps({
  stats: Object
});

const cards = computed(() => [
  { label: 'Total Ingested Messages', value: props.stats?.total_messages || 0, icon: MessageSquare, color: '#6366f1' },
  { label: 'Pending Scheduled Replies', value: props.stats?.pending_replies || 0, icon: Clock, color: '#f59e0b' },
  { label: 'Dispatched Auto-Replies', value: props.stats?.dispatched_replies || 0, icon: CheckCircle2, color: '#10b981' },
  { label: 'Active Schedule Policies', value: props.stats?.active_policies || 4, icon: ShieldCheck, color: '#06b6d4' },
]);
</script>
