frappe.pages['money-transfer'].on_page_load = function(wrapper) {
    var page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'Money Transfer',
        single_column: true
    });

    const dashboardCSS = `
        <style>
            .smarttransport-dashboard {
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
                background: #ffffff;
                color: #374151;
                min-height: 100vh;
                padding: 1.5rem;
                margin: -15px;
            }

            .dashboard-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 2rem;
                padding-bottom: 1.5rem;
                border-bottom: 1px solid #e5e7eb;
            }

            .dashboard-title {
                font-size: 2rem;
                font-weight: 700;
                color: #111827;
                background: linear-gradient(135deg, #3b82f6, #8b5cf6);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }

            .role-indicator {
                background: rgba(59, 130, 246, 0.1);
                border: 1px solid rgba(59, 130, 246, 0.2);
                border-radius: 20px;
                padding: 0.5rem 1rem;
                color: #3b82f6;
                font-size: 0.875rem;
                font-weight: 500;
            }

            .dashboard-actions {
                display: flex;
                gap: 1rem;
                align-items: center;
            }

            .search-container {
                position: relative;
            }

            .dashboard-search {
                background: #f9fafb;
                border: 1px solid #d1d5db;
                border-radius: 12px;
                padding: 0.75rem 1rem 0.75rem 2.5rem;
                color: #374151;
                width: 300px;
                transition: all 0.3s ease;
            }

            .dashboard-search:focus {
                outline: none;
                border-color: #3b82f6;
                box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
                background: #ffffff;
            }

            .search-icon {
                position: absolute;
                left: 0.75rem;
                top: 50%;
                transform: translateY(-50%);
                color: #9ca3af;
                width: 16px;
                height: 16px;
            }

            .notification-btn {
                background: #f9fafb;
                border: 1px solid #d1d5db;
                border-radius: 12px;
                padding: 0.75rem;
                color: #6b7280;
                cursor: pointer;
                transition: all 0.3s ease;
                position: relative;
            }

            .notification-btn:hover {
                background: rgba(59, 130, 246, 0.1);
                color: #3b82f6;
                transform: translateY(-2px);
                border-color: #3b82f6;
            }

            .notification-badge {
                position: absolute;
                top: -4px;
                right: -4px;
                background: #ef4444;
                color: white;
                border-radius: 50%;
                width: 18px;
                height: 18px;
                font-size: 0.75rem;
                display: flex;
                align-items: center;
                justify-content: center;
            }

            .stats-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
                gap: 1.5rem;
                margin-bottom: 2rem;
            }

            .stat-card {
                background: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 16px;
                padding: 1.5rem;
                position: relative;
                overflow: hidden;
                transition: all 0.3s ease;
                cursor: pointer;
                box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
            }

            .stat-card:hover {
                transform: translateY(-4px);
                box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
                border-color: #d1d5db;
            }

            .stat-card::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                height: 2px;
                background: var(--accent-color);
            }

            .stat-card.vehicles { --accent-color: linear-gradient(90deg, #3b82f6, #1d4ed8); }
            .stat-card.routes { --accent-color: linear-gradient(90deg, #10b981, #059669); }
            .stat-card.passengers { --accent-color: linear-gradient(90deg, #f59e0b, #d97706); }
            .stat-card.efficiency { --accent-color: linear-gradient(90deg, #8b5cf6, #7c3aed); }
            .stat-card.revenue { --accent-color: linear-gradient(90deg, #06b6d4, #0891b2); }
            .stat-card.status { --accent-color: linear-gradient(90deg, #84cc16, #65a30d); }

            .stat-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 1rem;
            }

            .stat-title {
                color: #6b7280;
                font-size: 0.875rem;
                font-weight: 500;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }

            .stat-icon {
                width: 40px;
                height: 40px;
                border-radius: 10px;
                display: flex;
                align-items: center;
                justify-content: center;
                color: white;
            }

            .stat-value {
                font-size: 2.5rem;
                font-weight: 700;
                color: #335fbc;
                margin-bottom: 0.5rem;
            }

            .stat-change {
                display: flex;
                align-items: center;
                gap: 0.25rem;
                font-size: 0.875rem;
            }

            .stat-change.positive { color: #10b981; }
            .stat-change.negative { color: #ef4444; }
            .stat-change.neutral { color: #335fbc; }

            .charts-grid {
                display: grid;
                grid-template-columns: 2fr 1fr;
                gap: 1.5rem;
                margin-bottom: 2rem;
            }

            .chart-card {
                background: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 16px;
                padding: 1.5rem;
                position: relative;
                overflow: hidden;
                box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
            }

            .chart-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 1.5rem;
            }

            .chart-title {
                font-size: 1.25rem;
                font-weight: 600;
                color: #111827;
            }

            .chart-filters {
                display: flex;
                gap: 0.5rem;
            }

            .filter-btn {
                background: #f3f4f6;
                border: 1px solid #d1d5db;
                border-radius: 8px;
                padding: 0.5rem 1rem;
                color: #374151;
                font-size: 0.875rem;
                cursor: pointer;
                transition: all 0.3s ease;
            }

            .filter-btn:hover, .filter-btn.active {
                background: #3b82f6;
                color: #ffffff;
                border-color: #3b82f6;
                transform: translateY(-1px);
            }

            .chart-placeholder {
                height: 300px;
                background: linear-gradient(135deg, #f3f4f6, #e5e7eb);
                border-radius: 12px;
                display: flex;
                align-items: center;
                justify-content: center;
                color: #6b7280;
                font-style: italic;
                position: relative;
                overflow: hidden;
                border: 1px dashed #d1d5db;
            }

            .activity-item {
                display: flex;
                align-items: center;
                gap: 1rem;
                padding: 1rem 0;
                border-bottom: 1px solid #f3f4f6;
                transition: all 0.3s ease;
                cursor: pointer;
            }

            .activity-item:hover {
                background: #f9fafb;
                margin: 0 -1rem;
                padding: 1rem;
                border-radius: 8px;
            }

            .activity-item:last-child {
                border-bottom: none;
            }

            .activity-icon {
                width: 40px;
                height: 40px;
                border-radius: 10px;
                display: flex;
                align-items: center;
                justify-content: center;
                flex-shrink: 0;
            }

            .activity-content {
                flex: 1;
            }

            .activity-title {
                color: #111827;
                font-weight: 500;
                margin-bottom: 0.25rem;
            }

            .activity-time {
                color: #6b7280;
                font-size: 0.875rem;
            }

            .quick-actions {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 1rem;
                margin-bottom: 2rem;
            }

            .quick-action-btn {
                background: #ffffff;
                border: 1px solid #e5e7eb;
                border-radius: 12px;
                padding: 1rem;
                color: #374151;
                text-decoration: none;
                display: flex;
                align-items: center;
                gap: 0.75rem;
                transition: all 0.3s ease;
                cursor: pointer;
                box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
            }

            .quick-action-btn:hover {
                transform: translateY(-2px);
                background: #3b82f6;
                border-color: #3b82f6;
                color: #ffffff;
                box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
            }

            .dialog-btn {
                background: #10b981;
                color: #ffffff;
                border: none;
                border-radius: 12px;
                padding: 0.75rem 1.5rem;
                font-weight: 500;
                cursor: pointer;
                transition: all 0.3s ease;
                margin: 1rem 0;
            }

            .dialog-btn:hover {
                background: #059669;
                transform: translateY(-2px);
                box-shadow: 0 10px 15px -3px rgba(16, 185, 129, 0.4);
            }

            .hidden {
                display: none !important;
            }

            @media (max-width: 1024px) {
                .charts-grid {
                    grid-template-columns: 1fr;
                }
            }

            @media (max-width: 768px) {
                .dashboard-header {
                    flex-direction: column;
                    gap: 1rem;
                    align-items: stretch;
                }

                .dashboard-actions {
                    flex-direction: column;
                }

                .dashboard-search {
                    width: 100%;
                }

                .stats-grid {
                    grid-template-columns: 1fr;
                }
            }
        </style>
    `;

    // Dashboard functionality
    class SmartTransportDashboard {
        constructor() {
            this.currentUser = frappe.session.user;
            this.userRoles = frappe.user_roles;
            this.userRole = this.determineUserRole();
            this.initializeEventHandlers();
            this.startRealTimeUpdates();
        }

        determineUserRole() {
            // Check user roles to determine primary role
            if (this.userRoles.includes('System Manager') || this.userRoles.includes('Administrator')) {
                return 'Admin';
            }
            return 'Admin'; // Default fallback
        }

        renderDashboard() {
            const dashboardHTML = `
                <div class="smarttransport-dashboard">
                    ${this.renderQuickActions()}
                </div>
            `;

            $(page.body).html(dashboardCSS + dashboardHTML);
        }

        renderQuickActions() {
            const actions = this.getQuickActions();
            if (!actions.length) return '';

            return `
                <section class="quick-actions">
                    ${actions.map(action => `
                        <div class="quick-action-btn" data-action="${action.action}">
                            <div class="stat-icon" style="background: ${action.color}; width: 32px; height: 32px;">
                                ${action.icon}
                            </div>
                            <span>${action.label}</span>
                        </div>
                    `).join('')}
                </section>
            `;
        }

        getQuickActions() {
            const actions = {
                'Admin': [
                    {
                        label: 'Access Forex',
                        action: 'new-access-forex',
                        color: 'linear-gradient(135deg, #3b82f6, #1d4ed8)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>'
                    },
                    {
                        label: 'Ecocash',
                        action: 'new-ecocash',
                        color: 'linear-gradient(135deg, #3b82f6, #1d4ed8)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>'
                    },
                    {
                        label: 'InnBucks',
                        action: 'new-innbucks',
                        color: 'linear-gradient(135deg, #10b981, #059669)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>'
                    },
                    {
                        label: 'MamaMoney',
                        action: 'new-mama-money',
                        color: 'linear-gradient(135deg, #f59e0b, #d97706)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path></svg>'
                    },
                    {
                        label: 'Omari',
                        action: 'new-omari',
                        color: 'linear-gradient(135deg, #1013b9, #052096)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>'
                    },
                    {
                        label: 'Ria',
                        action: 'new-ria',
                        color: 'linear-gradient(135deg, #3b82f6, #1d4ed8)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>'
                    },
                    {
                        label: 'Tx Money Transfer',
                        action: 'new-tx-money-transfer',
                        color: 'linear-gradient(135deg, #10b981, #059669)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>'
                    },
                    {
                        label: 'World Remit',
                        action: 'new-world-remit',
                        color: 'linear-gradient(135deg, #f59e0b, #d97706)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path></svg>'
                    },
					{
                        label: 'Smile Cash Wallet',
                        action: 'new-smile-cash-cash',
                        color: 'linear-gradient(135deg, #3b82f6, #1d4ed8)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>'
                    },
					{
                        label: 'Steward Remit',
                        action: 'new-steward-remit',
                        color: 'linear-gradient(135deg, #10b981, #059669)',
                        icon: '<svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path></svg>'
                    }
                ]
            };

            return actions[this.userRole] || [];
        }

        // Dialog functionality
        showCustomDialog() {
            let dialog = new frappe.ui.Dialog({
                title: 'E-Float Transaction',
                fields: [
                    {
                        label: 'Posting Date',
                        fieldname: 'posting_date',
                        fieldtype: 'Date',
                        reqd: 1,
                        description: 'Enter Posting Date',
                    },
                    {
                        label: 'Service',
                        fieldname: 'service',
                        fieldtype: 'Select',
                        options: 'Ecocash\nInnBucks\nOmari\nSmile Cash Wallet',
                        reqd: 1,
                        description: 'Select the service provider',
                        change: function() {
                            let service = this.get_value();
                            let effect_field = dialog.fields_dict.effect;

                            // Update Effect field options based on service
                            if (service === 'Ecocash') {
                                effect_field.df.options = 'Incoming\nOutgoing';
                                effect_field.refresh();
                            } else if (service === 'InnBucks') {
                                effect_field.df.options = 'Incoming\nOutgoing';
                                effect_field.refresh();
                            } else if (service === 'Omari') {
                                effect_field.df.options = 'Incoming\nOutgoing';
                                effect_field.refresh();
                            }else if (service === 'Smile Cash Wallet') {
                                effect_field.df.options = 'Incoming\nOutgoing';
                                effect_field.refresh();
                            }

                            // Clear effect field when service changes
                            dialog.set_value('effect', '');
                        }
                    },
                    {
                        label: 'Transaction Title',
                        fieldname: 'customer_name',
                        fieldtype: 'Data',
                        reqd: 1,
                        description: 'Enter the transaction title'
                    },
                    {
                        label: 'Amount',
                        fieldname: 'amount',
                        fieldtype: 'Currency',
                        reqd: 1,
                        description: 'Enter the transaction amount'
                    },
                    {
                        label: 'Effect',
                        fieldname: 'effect',
                        fieldtype: 'Select',
                        options: '',
                        reqd: 1,
                        description: 'Select the transaction effect'
                    }
                ],
                size: 'medium',
                primary_action_label: 'Submit Transaction',
                primary_action(values) {
                    // Validate all required fields
                    if (!values.service || !values.customer_name || !values.amount || !values.effect) {
                        frappe.msgprint('Please fill all required fields');
                        return;
                    }

                    // Process the dialog values
                    console.log('Transaction submitted:', values);

                    // Show loading indicator
                    frappe.show_alert({
                        message: 'Processing transaction...',
                        indicator: 'blue'
                    });

                    // Simulate processing
                    setTimeout(() => {
                        // Create a new MTA Transaction with the dialog values
                        frappe.call({
                            method: 'mta.money_transfer_agency.doctype.mta_transactions.mta_transactions.create_mta_transaction',
                            args: {
                                service: values.service,
                                customer_name: values.customer_name,
                                amount: values.amount,
                                transaction_type: values.effect,
                                posting_date: values.posting_date
                            },
                            callback: function(response) {
                                if (response.message && response.message.success) {
                                    frappe.show_alert({
                                        message: `${values.service} transaction for ${values.customer_name} created successfully! Transaction ID: ${response.message.name}`,
                                        indicator: 'green'
                                    });

                                    dialog.hide();

                                    // Optionally refresh the page or redirect to the created document
                                    // frappe.set_route('Form', 'MTA Transactions', response.message.name);
                                } else {
                                    frappe.show_alert({
                                        message: response.message.error || 'Failed to create transaction',
                                        indicator: 'red'
                                    });
                                }
                            },
                            error: function(error) {
                                console.error('Error creating transaction:', error);
                                frappe.show_alert({
                                    message: 'An error occurred while creating the transaction',
                                    indicator: 'red'
                                });
                            }
                        });
                    }, 1500);
                },
                secondary_action_label: 'Cancel',
                secondary_action() {
                    dialog.hide();
                }
            });

            // Add custom validation
            dialog.fields_dict.amount.df.onchange = function() {
                let amount = this.get_value();
                if (amount && amount < 0) {
                    frappe.msgprint('Amount cannot be negative');
                    this.set_value(0);
                }
            };

            // Add customer name validation
            dialog.fields_dict.customer_name.df.onchange = function() {
                let customer_name = this.get_value();
                // if (customer_name && customer_name.length < 2) {
                //     frappe.msgprint('Transaction title must be at least 2 characters long');
                // }
            };

            dialog.show();
        }

        getActivityTitle() {
            const titles = {
                'Admin': 'System Activity',
            };
            return titles[this.userRole] || 'Recent Activity';
        }

        initializeEventHandlers() {
            // Render dashboard first
            this.renderDashboard();

            // NEW: Dialog button event handler
            $(document).on('click', '#open-custom-dialog', () => {
                this.showCustomDialog();
            });

            // Search functionality
            $(document).on('input', '.dashboard-search', (e) => {
                this.handleSearch(e.target.value);
            });

            // Notification button
            $(document).on('click', '.notification-btn', () => {
                this.showNotifications();
            });

            // Filter buttons
            $(document).on('click', '.filter-btn', (e) => {
                const btn = $(e.target);
                $('.filter-btn').removeClass('active');
                btn.addClass('active');
                this.filterRecords(btn.data('filter'));
            });

            // Quick action buttons
            $(document).on('click', '.quick-action-btn', (e) => {
                const action = $(e.currentTarget).data('action');
                this.handleQuickAction(action);
            });

            // Stat card clicks
            $(document).on('click', '.stat-card', (e) => {
                const doctype = $(e.currentTarget).data('doctype');
                if (doctype) {
                    this.openDocTypeList(doctype);
                }
            });

            // Activity items
            $(document).on('click', '.activity-item', (e) => {
                this.handleActivityClick(e);
            });
        }

        async getDocCount(doctype, filters = {}) {
            try {
                // Build filter object based on user role
                let finalFilters = { ...filters };

                const result = await frappe.db.count(doctype, finalFilters);
                return result;
            } catch (error) {
                console.error(`Error getting count for ${doctype}:`, error);
                return 0;
            }
        }

        async loadRoleSpecificActivity() {
            try {
                let recentDocs = [];

                if (this.userRole === 'Admin') {
                    // Admin sees all recent activity
                    recentDocs = await frappe.db.get_list('AB Transaction', {
                        fields: ['name', 'creation'],
                        limit: 5,
                        order_by: 'creation desc'
                    });
                }

            } catch (error) {
                console.error('Error loading role-specific activity:', error);
            }
        }

        handleQuickAction(action) {
            const actions = {
                // Admin actions
                'new-access-forex': () => frappe.new_doc('MTA Transactions', {'service': 'Access Forex'}),
                'new-ecocash': () => frappe.new_doc('MTA Transactions', {'service': 'Ecocash'}),
                'new-innbucks': () => frappe.new_doc('MTA Transactions', {'service': 'InnBucks'}),
                'new-mama-money': () => frappe.new_doc('MTA Transactions', {'service': 'MamaMoney'}),
                'new-omari': () => frappe.new_doc('MTA Transactions', {'service': 'Omari'}),
                'new-ria': () => frappe.new_doc('MTA Transactions', {'service': 'Ria'}),
                'new-tx-money-transfer': () => frappe.new_doc('MTA Transactions', {'service': 'Tx Money Transfer'}),
                'new-world-remit': () => frappe.new_doc('MTA Transactions', {'service': 'World Remit'}),
				'new-smile-cash-cash': () => frappe.new_doc('MTA Transactions', {'service': 'Smile Cash Wallet'}),
				'new-steward-remit': () => frappe.new_doc('MTA Transactions', {'service': 'Steward Remit'}),
            };

            if (actions[action]) {
                actions[action]();
            } else {
                frappe.show_alert({
                    message: `Action "${action}" not implemented yet`,
                    indicator: 'orange'
                });
            }
        }

        filterRecords(filter) {
            const placeholder = $('#main-chart');
            placeholder.html('<div class="loading">Loading filtered data...</div>');

            setTimeout(() => {
                const filterTexts = {
                    'Admin': {
                        'overview': 'Showing system overview',
                    }
                };

                const text = filterTexts[this.userRole]?.[filter] || 'Loading data...';
                placeholder.html(`<div>${text}</div>`);
            }, 1000);
        }

        openDocTypeList(doctype) {
            let filters = {};
            frappe.set_route('List', doctype, filters);
        }

        handleActivityClick(e) {
            const item = $(e.currentTarget);
            const doctype = item.data('doctype');
            const docname = item.data('docname');

            if (doctype && docname) {
                frappe.set_route('Form', doctype, docname);
            }
        }

        startRealTimeUpdates() {
            // Update dashboard every 30 seconds
            setInterval(() => {
                this.updateStatCards();
            }, 30000);
        }

        updateStatCards() {
            // Add subtle animation to indicate real-time updates
            $('.stat-value').each(function() {
                $(this).css('color', '#3b82f6');
                setTimeout(() => {
                    $(this).css('color', '#3b82f6');
                }, 1000);
            });
        }
    }

    // Initialize dashboard
    const dashboard = new SmartTransportDashboard();
	page.add_button('View E-Float Balance', () => {
        frappe.set_route('query-report', 'E Float At Till Level');
    }).addClass('btn-primary');

    // Add button to page header - CORRECTED VERSION
    page.add_button('Process E-Floats', () => {
        dashboard.showCustomDialog();
    }).addClass('btn-primary');

    // Make dashboard instance available globally for debugging
    window.smartTransportDashboard = dashboard;
};
