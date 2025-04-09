export interface UserPersona {
  id: string;
  name: string;
  demographics: {
    ageRange: string;
    gender: string;
    location: string;
    incomeLevel: string;
    urbanRural: 'urban' | 'rural';
  };
  purchaseHabits: {
    frequency: 'daily' | 'weekly' | 'monthly' | 'occasionally';
    categories: string[];
    purpose: 'personal' | 'household' | 'business';
  };
  constraints: {
    availability: boolean;
    affordability: boolean;
  };
}

export interface SMEProfile {
  id: string;
  name: string;
  country: string;
  region: string;
  category: string;
  revenue: number;
  employeeCount: number;
  products: string[];
}

export interface ConsumerProfile {
  id: string;
  demographics: {
    gender: string;
    ageGroup: string;
    incomeLevel: string;
    location: {
      country: string;
      region: string;
      urbanRural: 'urban' | 'rural';
    };
  };
  purchaseHabits: {
    frequency: 'daily' | 'weekly' | 'monthly' | 'occasionally';
    categories: string[];
    purpose: 'personal' | 'household' | 'business';
  };
}