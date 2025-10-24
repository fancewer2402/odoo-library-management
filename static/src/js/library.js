/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component } from "@odoo/owl";

export class LibraryDashboard extends Component {
    static template = "library_management.Dashboard";
    
    setup() {
        super.setup();
        this.loadDashboardData();
    }
    
    async loadDashboardData() {
        // Load dashboard statistics
        const stats = await this.orm.call("library.book", "get_dashboard_stats");
        this.stats = stats;
    }
}

registry.category("view_widgets").add("library_dashboard", LibraryDashboard);

