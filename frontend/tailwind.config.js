const v = (name) => `hsl(var(--${name}) / <alpha-value>)`;

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        background: v("background"),
        foreground: v("foreground"),
        primary: { DEFAULT: v("primary"), foreground: v("primary-foreground"), hover: v("primary-hover"), soft: v("primary-soft"), wash: v("primary-wash") },
        muted: { DEFAULT: v("muted"), foreground: v("muted-foreground") },
        readable: "#6B6353", // muted-foreground is only 3.5:1 on white
        accent: v("accent"),
        border: v("border"),
        input: v("input"),
        ring: v("ring"),
        warning: { DEFAULT: v("warning"), soft: v("warning-soft") },
        success: { DEFAULT: v("success"), soft: v("success-soft") },
        destructive: { DEFAULT: v("destructive"), soft: v("destructive-soft") },
      },
      borderRadius: { lg: "var(--radius)" },
    },
  },
};
