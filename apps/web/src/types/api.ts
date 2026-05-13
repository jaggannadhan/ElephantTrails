export type UserRole =
  | "AGRONOMIST"
  | "ASPIRING_AGRONOMIST"
  | "STUDENT"
  | "FARMER"
  | "RESEARCHER"
  | "FPO_OR_NGO"
  | "SUSTAINABLE_LIVING_ENTHUSIAST"
  | "ADMIN";

export type TrustLabel =
  | "COMMUNITY_EXPERIENCE"
  | "EXPERT_INSIGHT"
  | "RESEARCH_BACKED"
  | "GOVERNMENT_SOURCE"
  | "NEEDS_LOCAL_VALIDATION"
  | "RISKY_UNVERIFIED_ADVICE";

export interface ProfilePayload {
  bio: string | null;
  profile_image_url: string | null;
  district: string | null;
  city: string | null;
  state: string | null;
  country: string | null;
  expertise_tags: string[];
  crops_interested: string[];
}

export interface UserMe {
  id: string;
  email: string;
  name: string;
  role: UserRole;
  preferred_language: string;
  is_active: boolean;
  created_at: string;
  is_verified_agronomist: boolean;
  profile: ProfilePayload | null;
}

export interface AuthResponse {
  access_token: string;
  token_type: "bearer";
  user: UserMe;
}

export interface Crop {
  id: string;
  name_en: string;
  name_ta: string | null;
  category: string | null;
}

export interface ProfileUpdate {
  bio?: string | null;
  profile_image_url?: string | null;
  district?: string | null;
  city?: string | null;
  state?: string | null;
  country?: string | null;
  expertise_tags?: string[];
  crops_interested?: string[];
}

export interface UserMeUpdate {
  name?: string;
  preferred_language?: "en" | "ta";
  profile?: ProfileUpdate;
}

export interface ApiErrorPayload {
  detail: string | { msg: string; loc: (string | number)[] }[];
}
