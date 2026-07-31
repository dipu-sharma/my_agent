<template>
  <aside class="sidebar">
    <div class="brand-header">
      <div class="brand-icon">
        <Bot :size="24" color="#ffffff" />
      </div>
      <div class="brand-title">Agent Console</div>
    </div>

    <ul class="nav-list">
      <li
        v-for="item in navItems"
        :key="item.id"
        :class="['nav-item', { active: activeTab === item.id }]"
        @click="$emit('update:activeTab', item.id)"
      >
        <component :is="item.icon" :size="18" />
        <span>{{ item.label }}</span>
      </li>
    </ul>
  </aside>
</template>

<script setup>
import { MessageSquare, Clock, Send, PlayCircle, Bot } from 'lucide-vue-next';

defineProps({
  activeTab: String
});

defineEmits(['update:activeTab']);

const navItems = [
  { id: 'inbox', label: 'Multi-Channel Inbox', icon: MessageSquare },
  { id: 'schedules', label: 'Schedule & Policies', icon: Clock },
  { id: 'outbound', label: 'Outbound Reply Queue', icon: Send },
  { id: 'simulator', label: 'Live Channel Simulator', icon: PlayCircle },
];
</script>
