import "@fontsource-variable/geist";
import "@fontsource/hanken-grotesk/400.css";
import "@fontsource/hanken-grotesk/500.css";
import "@fontsource/hanken-grotesk/600.css";
import "./index.css";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Toaster } from "sonner";
import PortalLayout from "./components/PortalLayout";
import Applications from "./pages/Applications";
import Apply, { Address, Documents, Placeholder, Products } from "./pages/Apply";
import Contracts from "./pages/Contracts";
import Policies from "./pages/Policies";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route element={<PortalLayout />}>
          <Route path="/policies" element={<Policies />} />
          <Route path="/applications" element={<Applications />} />
          <Route path="/contracts" element={<Contracts />} />
        </Route>
        <Route path="/apply" element={<Apply />}>
          <Route index element={<Products />} />
          <Route path="documents" element={<Documents />} />
          <Route path="address" element={<Address />} />
          <Route path="organization" element={<Placeholder title="Organization" />} />
          <Route path="review" element={<Placeholder title="Review" />} />
        </Route>
        <Route path="*" element={<Navigate to="/contracts" replace />} />
      </Routes>
    </BrowserRouter>
    <Toaster position="bottom-right" />
  </StrictMode>,
);
