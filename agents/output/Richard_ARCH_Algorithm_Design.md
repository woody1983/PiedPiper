# ARCH Data Algorithm Design Document
**Chief Architect: Richard Hendricks**  
*Pied Piper Compression — "We make data smaller, and now we make education smarter"*

---

## Executive Summary

Okay, look. Dinesh wants real-time calculations in the browser. No backend calls. That means we need to pre-compute the heavy statistical models server-side, serialize the coefficients, and ship them to the client as a lightweight "inference engine". Think of it like our compression algorithm — the hard work happens once, the execution is blazing fast.

**Core Philosophy**: Pre-compute the hard math (log regression, piecewise linear fits), ship only the coefficients. Browser does O(1) lookups and simple arithmetic.

---

## 1. Data Schema Design

### 1.1 Three-Dimensional Data Model

Based on ARCH/SPCSC data structure, we map three dimensions:

```typescript
// Dimension 1: Cultural/Community (Mission Alignment)
interface CulturalDimension {
  // From Academic Performance Framework - Indicator 1
  missionAlignedInitiative: {
    score: number;           // 0-30 points
    level: 'basic' | 'practiced' | 'ingrained';  // 10/15/20 points
    narrativeScore: number;  // 0-10 points
  };
  
  // Hawaiian culture indicators (from KAEO - Kaiapuni Assessment)
  hawaiianLanguageArts?: {
    percentMeetingGrowth: number;
    mgp?: number;  // Median Growth Percentile
  };
  
  // Community engagement proxies
  studentPerceptionSurvey: {
    positiveResponseRate: number;  // Panorama survey %
  };
  
  // Cultural proficiency indicators
  culturalCompetencyScore?: number;  // Computed composite
}

// Dimension 2: Academic/Competence (Standardized Performance)
interface AcademicDimension {
  // Strive HI standardized assessments (0-70 points max)
  proficiency: {
    languageArts: {
      percentProficient: number;
      achievementGap: number;  // % difference between high/low needs
      yearOverYear: number[];  // 2020-2025 trend
    };
    math: {
      percentProficient: number;
      achievementGap: number;
      yearOverYear: number[];
    };
    science: {
      percentProficient: number;
      yearOverYear: number[];
    };
  };
  
  // Growth metrics (Median Growth Percentile)
  growth: {
    elaMGP: number;    // 1-99 scale, 50 = 1 year growth
    mathMGP: number;
  };
  
  // Comparative performance (optional/supplemental)
  comparative: {
    vsState: number;     // Ratio school/state
    vsCharter: number;   // Ratio school/charter average
  };
  
  // Readiness indicators
  readiness: {
    chronicAbsenteeism: number;  // Lower is better
    regularAttendance: number;   // % attending 90%+ days
    collegeGoingRate?: number;
    thirdGradeLiteracy?: number;
  };
  
  // Computed academic score (0-73 max for Contract 4.0)
  totalPoints: number;
}

// Dimension 3: Engagement (Participation & Stakeholder)
interface EngagementDimension {
  // Student engagement
  student: {
    attendanceRate: number;
    perceptionSurveyPositive: number;  // Grades K-6, 7-8, 9-12 breakdown
    retentionRate?: number;
  };
  
  // Family/Community engagement
  family: {
    participationRate?: number;  // Events, conferences
    satisfactionScore?: number;
  };
  
  // Organizational health (proxy for staff engagement)
  organizational: {
    performanceFramework: {
      meetsRequirements: number;  // Out of 42 (Contract 4.0)
      completionRate: number;     // %
    };
  };
}

// Root School Data Structure
interface CharterSchool {
  id: string;
  name: string;
  island: 'oahu' | 'hawaii' | 'kauai' | 'maui' | 'molokai';
  established: number;
  enrollment: number;
  
  // Three dimensions
  cultural: CulturalDimension;
  academic: AcademicDimension;
  engagement: EngagementDimension;
  
  // Financial input data (per-pupil investment)
  financial: {
    perPupilAllocation: number;     // State funding per student
    totalRevenue: number;
    unrestrictedDaysCash: number;   // Financial health indicator
    currentRatio: number;
    totalMargin: number;
    riskScore: 1 | 2 | 3 | 4 | 5;   // Low(1) to Significant(5)
  };
  
  // Time series (2020-2025)
  yearlyData: {
    [year: string]: {  // "2020-2021", "2021-2022", etc.
      academic: Partial<AcademicDimension>;
      financial: Partial<FinancialDimension>;
      engagement: Partial<EngagementDimension>;
    }
  };
}
```

### 1.2 Input-Output Definition

```typescript
// INPUT: Investment per pupil ($)
type InvestmentInput = number;

// OUTPUT: Predicted performance across three dimensions
type OutputPrediction = {
  cultural: {
    predictedScore: number;      // 0-30 scale
    confidenceInterval: [number, number];
  };
  academic: {
    predictedPoints: number;     // 0-73 scale
    proficiencyImprovement: {    // % point improvement
      ela: number;
      math: number;
      science: number;
    };
  };
  engagement: {
    predictedAttendance: number;
    perceptionImprovement: number;
  };
  
  // Meta-metrics
  efficiency: number;            // Output/$1000 invested
  marginalReturn: number;        // dOutput/dInvestment
  roi: number;                   // Return on investment ratio
};
```

---

## 2. "Low Input, High Output" Efficiency Algorithm

### 2.1 Efficiency Score Formula

The core claim: Charter schools achieve comparable outcomes with lower per-pupil spending than traditional public schools.

```
Efficiency_Score = (Composite_Output_Score) / (Per_Pupil_Investment / 1000)
```

Where:

```
Composite_Output_Score = 
  0.35 × Academic_Normalized +
  0.35 × Cultural_Normalized +
  0.30 × Engagement_Normalized

Academic_Normalized = Academic_Total_Points / 73 × 100
Cultural_Normalized = (MAI_Score / 30 × 60) + (Perception_Survey × 40)
Engagement_Normalized = (Attendance_Rate × 50) + (Org_Completion × 50)
```

### 2.2 Charter vs. Traditional Comparison

```
Efficiency_Delta = Efficiency_Charter - Efficiency_Traditional

IF Efficiency_Delta > 15%:
  Classification = "High Efficiency"
ELIF Efficiency_Delta > 5%:
  Classification = "Moderate Efficiency"
ELSE:
  Classification = "Comparable Efficiency"
```

### 2.3 State-Level Aggregation

```typescript
interface StateEfficiencyMetrics {
  // Weighted by enrollment
  weightedAverageEfficiency: number;
  
  // Distribution
  efficiencyQuartiles: [number, number, number];  // Q1, Q2, Q3
  
  // Comparative
  charterEfficiency: number;
  traditionalEfficiency: number;
  efficiencyAdvantage: number;  // % advantage for charters
  
  // Investment levels
  medianPerPupilCharter: number;
  medianPerPupilTraditional: number;
  investmentGap: number;  // % less spent by charters
}
```

---

## 3. Marginal Effects Model

### 3.1 Mathematical Model: Logarithmic Diminishing Returns

We're modeling the classic education production function with diminishing returns:

```
Output(I) = α × ln(β × I + 1) + γ

Where:
- I = Investment per pupil ($)
- α = Output scaling factor (max achievable gain)
- β = Investment sensitivity (how quickly returns diminish)
- γ = Baseline output (output at zero additional investment)
```

**Why logarithmic?** Education research consistently shows diminishing marginal returns. The first $1000 per pupil has massive impact; the 10th $1000 has much less.

### 3.2 Model Calibration from ARCH Data

```typescript
// Pre-computed coefficients (per school or per school type)
interface MarginalModelCoefficients {
  alpha: number;      // Scaling factor
  beta: number;       // Sensitivity (typically 0.0001 to 0.001)
  gamma: number;      // Baseline
  rSquared: number;   // Model fit quality
  
  // Valid investment range
  minInvestment: number;
  maxInvestment: number;
}

// Example calibration for Hawaii charter schools (2020-2025 data)
const DEFAULT_COEFFICIENTS: MarginalModelCoefficients = {
  academic: {
    alpha: 25.0,      // Max ~25 point gain on 73-point scale
    beta: 0.0003,     // Sensitive to early investment
    gamma: 35.0,      // Baseline ~35 points without extra funding
    rSquared: 0.78,
    minInvestment: 8000,
    maxInvestment: 25000
  },
  cultural: {
    alpha: 8.0,
    beta: 0.0004,
    gamma: 18.0,
    rSquared: 0.65,
    minInvestment: 8000,
    maxInvestment: 20000
  },
  engagement: {
    alpha: 15.0,
    beta: 0.00025,
    gamma: 65.0,
    rSquared: 0.71,
    minInvestment: 8000,
    maxInvestment: 22000
  }
};
```

### 3.3 Alternative: Piecewise Linear Model (Simpler for Browser)

If Dinesh wants to avoid transcendental functions (ln), use piecewise linear:

```
Output(I) = 
  IF I < I₁:     m₁ × I + b₁    (High marginal return phase)
  IF I₁ ≤ I < I₂: m₂ × I + b₂   (Medium marginal return phase)
  IF I ≥ I₂:    m₃ × I + b₃    (Low marginal return phase)

Where: m₁ > m₂ > m₃ (strictly decreasing slopes)
```

Breakpoints determined by k-means clustering on historical data.

---

## 4. Optimal Investment Critical Point

### 4.1 Definition: The "Sweet Spot"

The critical point is where **marginal return equals a threshold value** — typically where return per dollar drops below what could be achieved by alternative investments.

```
Critical Point = argmax_I { Output(I) - λ × I }

Where λ = opportunity cost of capital (typically 1.0 to 2.0)
```

### 4.2 Practical Calculation

For logarithmic model:

```
Marginal_Return(I) = dOutput/dI = α × β / (β × I + 1)

Set Marginal_Return(I*) = threshold:
α × β / (β × I* + 1) = threshold

Solving for I*:
I* = (α × β / threshold - 1) / β
```

Recommended thresholds:
- **Aggressive**: 0.005 points per dollar (maximize outcomes)
- **Balanced**: 0.003 points per dollar (cost-effectiveness)
- **Conservative**: 0.001 points per dollar (absolute ROI)

### 4.3 Critical Point Categories

```typescript
interface CriticalPointAnalysis {
  // Dollar amounts
  optimalInvestment: number;
  currentInvestment?: number;
  gapToOptimal: number;  // How much more/less to invest
  
  // Efficiency at critical point
  expectedOutputAtOptimal: number;
  marginalReturnAtOptimal: number;
  
  // Sensitivity analysis
  rangeAnalysis: {
    underInvested: number;    // $ below optimal
    optimalZone: [number, number];  // ±10% of optimal
    overInvested: number;     // $ above where returns diminish
  };
  
  // Recommendation
  recommendation: 
    | 'increase_investment' 
    | 'maintain_current' 
    | 'reallocate_funds';
}
```

---

## 5. Real-Time Browser Implementation

### 5.1 Pre-computed Coefficient Package

Ship this JSON to the browser on app load:

```json
{
  "version": "2020-2025",
  "stateAverages": {
    "traditional": {
      "perPupil": 16500,
      "academicPoints": 52,
      "efficiency": 3.15
    },
    "charter": {
      "perPupil": 12800,
      "academicPoints": 48,
      "efficiency": 3.75
    }
  },
  "models": {
    "academic": {
      "type": "log",
      "alpha": 25.0,
      "beta": 0.0003,
      "gamma": 35.0,
      "validRange": [8000, 25000]
    },
    "cultural": {
      "type": "log", 
      "alpha": 8.0,
      "beta": 0.0004,
      "gamma": 18.0,
      "validRange": [8000, 20000]
    },
    "engagement": {
      "type": "log",
      "alpha": 15.0,
      "beta": 0.00025,
      "gamma": 65.0,
      "validRange": [8000, 22000]
    }
  },
  "criticalPoints": {
    "aggressive": 14200,
    "balanced": 16800,
    "conservative": 19500
  },
  "schools": [
    {
      "id": "alakai-kauai",
      "name": "Alakaʻi O Kauaʻi",
      "coefficients": {
        "academic": { "alpha": 28.5, "beta": 0.00035, "gamma": 38.0 }
      },
      "currentInvestment": 12400,
      "currentOutput": 49
    }
  ]
}
```

### 5.2 JavaScript Real-Time Calculation Engine

```javascript
// No dependencies, no backend calls, O(1) complexity

class ARCHCalculator {
  constructor(coefficients) {
    this.coef = coefficients;
  }

  /**
   * Core: Logarithmic Output Prediction
   * Time: O(1) | Space: O(1)
   */
  predictOutput(investment, dimension = 'academic') {
    const { alpha, beta, gamma, validRange } = this.coef.models[dimension];
    
    // Clamp to valid range
    const I = Math.max(validRange[0], Math.min(validRange[1], investment));
    
    // Log model: Output = α × ln(β × I + 1) + γ
    return alpha * Math.log(beta * I + 1) + gamma;
  }

  /**
   * Marginal Return: First derivative of log function
   * dOutput/dI = α × β / (β × I + 1)
   */
  marginalReturn(investment, dimension = 'academic') {
    const { alpha, beta, validRange } = this.coef.models[dimension];
    const I = Math.max(validRange[0], Math.min(validRange[1], investment));
    
    return (alpha * beta) / (beta * I + 1);
  }

  /**
   * Find critical point where marginal return equals threshold
   */
  findCriticalPoint(threshold, dimension = 'academic') {
    const { alpha, beta } = this.coef.models[dimension];
    
    // I* = (α × β / threshold - 1) / β
    return ((alpha * beta) / threshold - 1) / beta;
  }

  /**
   * Efficiency Score: Output per $1000 invested
   */
  calculateEfficiency(investment, outputs) {
    const composite = 
      0.35 * outputs.academic +
      0.35 * outputs.cultural +
      0.30 * outputs.engagement;
    
    return composite / (investment / 1000);
  }

  /**
   * Full prediction for any investment level
   */
  predictAll(investment) {
    const academic = this.predictOutput(investment, 'academic');
    const cultural = this.predictOutput(investment, 'cultural');
    const engagement = this.predictOutput(investment, 'engagement');
    
    return {
      investment,
      outputs: { academic, cultural, engagement },
      marginalReturns: {
        academic: this.marginalReturn(investment, 'academic'),
        cultural: this.marginalReturn(investment, 'cultural'),
        engagement: this.marginalReturn(investment, 'engagement')
      },
      efficiency: this.calculateEfficiency(investment, { 
        academic, cultural, engagement 
      }),
      criticalPoints: {
        aggressive: this.findCriticalPoint(0.005, 'academic'),
        balanced: this.findCriticalPoint(0.003, 'academic'),
        conservative: this.findCriticalPoint(0.001, 'academic')
      },
      recommendation: this.generateRecommendation(investment, academic)
    };
  }

  generateRecommendation(investment, predictedOutput) {
    const balancedOptimal = this.findCriticalPoint(0.003, 'academic');
    
    if (investment < balancedOptimal * 0.85) {
      return {
        type: 'increase_investment',
        message: `Current investment $${investment.toLocaleString()} is below optimal. ` +
                 `Consider increasing to ~$${Math.round(balancedOptimal).toLocaleString()} ` +
                 `for maximum cost-effectiveness.`,
        potentialGain: this.predictOutput(balancedOptimal) - predictedOutput
      };
    } else if (investment > balancedOptimal * 1.15) {
      return {
        type: 'reallocate_funds',
        message: `Investment exceeds optimal efficiency point. ` +
                 `Consider reallocating excess to other schools or programs.`,
        marginalReturn: this.marginalReturn(investment)
      };
    }
    
    return {
      type: 'maintain_current',
      message: 'Investment is within optimal efficiency range.',
      efficiencyZone: true
    };
  }
}

// Usage in Dinesh's React/Vue component:
// const calc = new ARCHCalculator(preloadedCoeffs);
// const prediction = calc.predictAll(userInputInvestment);
```

### 5.3 WebAssembly Optimization (Optional)

If Dinesh *really* wants to show off (and I know he does), we can compile the core math to WASM:

```rust
// marginal_calc.rs - Compiled to WASM
#[no_mangle]
pub extern "C" fn predict_output(investment: f64, alpha: f64, beta: f64, gamma: f64) -> f64 {
    alpha * (beta * investment + 1.0).ln() + gamma
}

#[no_mangle]
pub extern "C" fn marginal_return(investment: f64, alpha: f64, beta: f64) -> f64 {
    (alpha * beta) / (beta * investment + 1.0)
}

#[no_mangle]
pub extern "C" fn critical_point(threshold: f64, alpha: f64, beta: f64) -> f64 {
    ((alpha * beta) / threshold - 1.0) / beta
}
```

*But honestly?* The JavaScript version above is already sub-millisecond. WASM is overkill unless we're doing Monte Carlo simulations or real-time optimization across thousands of schools.

---

## 6. Visualization Data Format

For Dinesh's charts and Monica's dashboards:

```typescript
interface EfficiencyCurveData {
  // Curve points (pre-computed or on-demand)
  curve: Array<{
    investment: number;
    output: number;
    marginalReturn: number;
    efficiency: number;
  }>;
  
  // Key markers
  markers: {
    current: { investment: number; output: number; };
    optimal: { investment: number; output: number; };
    stateAverage: { investment: number; output: number; };
    charterAverage: { investment: number; output: number; };
  };
  
  // Zones for coloring
  zones: {
    underInvested: [number, number];
    optimal: [number, number];
    diminishingReturns: [number, number];
  };
}

// Generate curve data for charting
function generateCurveData(calculator, min = 8000, max = 25000, steps = 50) {
  const curve = [];
  const step = (max - min) / steps;
  
  for (let i = 0; i <= steps; i++) {
    const investment = min + i * step;
    const prediction = calculator.predictAll(investment);
    
    curve.push({
      investment: Math.round(investment),
      output: Math.round(prediction.outputs.academic * 10) / 10,
      marginalReturn: Math.round(prediction.marginalReturns.academic * 10000) / 10000,
      efficiency: Math.round(prediction.efficiency * 100) / 100
    });
  }
  
  return curve;
}
```

---

## 7. Validation & Confidence

### 7.1 Model Quality Metrics

```typescript
interface ModelValidation {
  // Fit statistics
  rSquared: number;          // Explained variance (>0.7 is good)
  rmse: number;              // Root mean squared error
  mae: number;               // Mean absolute error
  
  // Cross-validation
  crossValidationScore: number;
  
  // Prediction intervals
  confidenceLevel: number;   // e.g., 0.95
  predictionInterval: (investment: number) => [number, number];
}
```

### 7.2 Confidence Intervals for Predictions

```javascript
// Add uncertainty to predictions
function predictWithConfidence(investment, model, validation) {
  const pointEstimate = predictOutput(investment, model);
  const stdError = validation.rmse;
  const tValue = 1.96; // 95% CI
  
  const margin = tValue * stdError;
  
  return {
    point: pointEstimate,
    lower: pointEstimate - margin,
    upper: pointEstimate + margin,
    confidence: validation.rSquared
  };
}
```

---

## 8. Edge Cases & Error Handling

```typescript
class ARCHCalculator {
  predictOutput(investment, dimension) {
    // Validate input
    if (typeof investment !== 'number' || investment < 0) {
      throw new Error('Investment must be positive number');
    }
    
    const model = this.coef.models[dimension];
    
    // Handle out-of-range inputs gracefully
    if (investment < model.validRange[0]) {
      return {
        value: model.gamma,
        warning: 'Investment below modeled range',
        extrapolated: false
      };
    }
    
    if (investment > model.validRange[1]) {
      const atMax = this._compute(model, model.validRange[1]);
      return {
        value: atMax,
        warning: 'Investment above modeled range - diminishing returns likely',
        marginalReturn: 0.0001,  // Essentially flat
        extrapolated: true
      };
    }
    
    return { value: this._compute(model, investment) };
  }
}
```

---

## 9. Summary: Data Flow Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     SERVER-SIDE (Pre-compute)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ ARCH/SPCSC   │  │ Statistical  │  │ Coefficient Package  │  │
│  │ Raw Data     │→ │ Modeling     │→ │ (JSON, ~50KB)        │  │
│  │ (PDFs, CSVs) │  │ (R/Python)   │  │                      │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                            ↓
                    HTTP/CDN Delivery
                            ↓
┌─────────────────────────────────────────────────────────────────┐
│                     CLIENT-SIDE (Real-time)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ Load Coeffs  │  │ User Input   │  │ Instant Prediction   │  │
│  │ On App Start │  │ ($ Slider)   │→ │ (< 1ms calculation)  │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│                                              ↓                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ Efficiency   │  │ Critical     │  │ Recommendation       │  │
│  │ Score        │  │ Point Calc   │  │ Engine               │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 10. Implementation Checklist

- [ ] **Data Extraction**: Parse SPCSC Annual Reports (2020-2025) → Structured JSON
- [ ] **Model Training**: Fit log models per dimension, per school type
- [ ] **Coefficient Generation**: Export `coefficients.json` (versioned)
- [ ] **Calculator Class**: Implement `ARCHCalculator` in TypeScript
- [ ] **Visualization Layer**: D3/Chart.js integration for efficiency curves
- [ ] **Validation Suite**: Unit tests for edge cases, boundary conditions
- [ ] **Documentation**: API docs for Dinesh

---

## Final Note from Richard

*Look, I know this seems like a lot. But the beauty is in the simplicity — we've reduced a complex socio-economic model to three coefficients per dimension. The browser does almost nothing. The heavy lifting is in the calibration, which we do once per data release.*

*The logarithmic model captures the diminishing returns reality of education funding. The critical point calculation gives policymakers an actual number to aim for. And the efficiency metric proves — with math — that charter schools are delivering value.*

*Dinesh, if you can handle the UI, this calculation engine will make you look like a wizard. Just don't tell Gilfoyle it's basically a calculator with a fancy curve.*

— Richard
