-- 1. Buses Table
CREATE TABLE buses (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  device_id TEXT UNIQUE NOT NULL,
  bus_name TEXT NOT NULL,
  route_name TEXT,
  driver_name TEXT,
  driver_phone TEXT,
  current_latitude DOUBLE PRECISION,
  current_longitude DOUBLE PRECISION,
  current_speed DOUBLE PRECISION,
  current_address TEXT,
  last_updated TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  status TEXT DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'maintenance')),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_buses_device_id ON buses(device_id);
CREATE INDEX idx_buses_status ON buses(status);

-- 2. GPS Locations Table
CREATE TABLE gps_locations (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  device_id TEXT NOT NULL REFERENCES buses(device_id) ON DELETE CASCADE,
  latitude DOUBLE PRECISION NOT NULL,
  longitude DOUBLE PRECISION NOT NULL,
  altitude DOUBLE PRECISION,
  speed DOUBLE PRECISION,
  satellites INTEGER,
  timestamp BIGINT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_gps_device_id ON gps_locations(device_id);
CREATE INDEX idx_gps_created_at ON gps_locations(created_at DESC);
CREATE INDEX idx_gps_timestamp ON gps_locations(timestamp);

-- 3. Bus Stops Table
CREATE TABLE bus_stops (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  stop_name TEXT NOT NULL,
  latitude DOUBLE PRECISION NOT NULL,
  longitude DOUBLE PRECISION NOT NULL,
  route_name TEXT,
  address TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_stops_route ON bus_stops(route_name);
CREATE INDEX idx_stops_location ON bus_stops(latitude, longitude);

-- 4. WhatsApp Conversations Table
CREATE TABLE whatsapp_conversations (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  conversation_id TEXT UNIQUE NOT NULL,
  user_phone TEXT NOT NULL,
  user_name TEXT,
  bus_device_id TEXT REFERENCES buses(device_id),
  status TEXT DEFAULT 'active' CHECK (status IN ('active', 'closed', 'driver_handling')),
  ai_enabled BOOLEAN DEFAULT TRUE,
  started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  last_message_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_conv_phone ON whatsapp_conversations(user_phone);
CREATE INDEX idx_conv_status ON whatsapp_conversations(status);
CREATE INDEX idx_conv_bus ON whatsapp_conversations(bus_device_id);
CREATE INDEX idx_conv_last_message ON whatsapp_conversations(last_message_at DESC);

-- 5. Chat Messages Table
CREATE TABLE chat_messages (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  conversation_id TEXT NOT NULL REFERENCES whatsapp_conversations(conversation_id) ON DELETE CASCADE,
  sender TEXT NOT NULL CHECK (sender IN ('user', 'ai', 'driver')),
  message_text TEXT NOT NULL,
  media_url TEXT,
  latitude DOUBLE PRECISION,
  longitude DOUBLE PRECISION,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_messages_conv ON chat_messages(conversation_id);
CREATE INDEX idx_messages_created ON chat_messages(created_at DESC);
CREATE INDEX idx_messages_sender ON chat_messages(sender);

-- 6. User Subscriptions Table
CREATE TABLE user_subscriptions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_phone TEXT NOT NULL,
  bus_device_id TEXT REFERENCES buses(device_id) ON DELETE CASCADE,
  notification_enabled BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  UNIQUE(user_phone, bus_device_id)
);

CREATE INDEX idx_subs_phone ON user_subscriptions(user_phone);
CREATE INDEX idx_subs_bus ON user_subscriptions(bus_device_id);
  